from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from django.utils import timezone
from .models import Booking, BookingReview
from users.models import User
from .serializers import (BookingSerializer, BookingCreateSerializer, 
                        BookingUpdateSerializer, BookingReviewSerializer)
from users.permissions import IsAdmin, IsTechnician, IsCustomer

class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return BookingCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return BookingUpdateSerializer
        return BookingSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or user.user_type == 'admin':
            return Booking.objects.all()
        elif user.user_type == 'technician':
            return Booking.objects.filter(technician=user)
        elif user.user_type == 'customer':
            return Booking.objects.filter(customer=user)
        return Booking.objects.none()

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def assign_technician(self, request, pk=None):
        booking = self.get_object()
        technician_id = request.data.get('technician_id')
        try:
            technician = User.objects.get(id=technician_id, user_type='technician')
            booking.technician = technician
            booking.status = 'assigned'
            booking.save()
            return Response(BookingSerializer(booking).data)
        except User.DoesNotExist:
            return Response({'error': 'Technician not found.'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'], permission_classes=[IsTechnician])
    def update_status(self, request, pk=None):
        booking = self.get_object()
        new_status = request.data.get('status')
        allowed_statuses = ['en_route', 'on_site']
        if new_status in allowed_statuses:
            booking.status = new_status
            booking.save()
            return Response(BookingSerializer(booking).data)
        return Response({'error': 'Invalid status update.'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def approve_start(self, request, pk=None):
        booking = self.get_object()
        user = request.user

        if user.user_type == 'customer' and booking.customer == user:
            booking.client_approved_start = True
        elif user.user_type == 'technician' and booking.technician == user:
            booking.technician_approved_start = True
        else:
            return Response({'error': 'You are not authorized to approve this booking.'}, status=status.HTTP_403_FORBIDDEN)
        
        booking.save()

        if booking.client_approved_start and booking.technician_approved_start:
            booking.status = 'in_progress'
            booking.start_time = timezone.now()
            booking.save()

        return Response(BookingSerializer(booking).data)

    @action(detail=True, methods=['post'], permission_classes=[IsTechnician])
    def complete_work(self, request, pk=None):
        booking = self.get_object()
        if booking.technician != request.user:
            return Response({'error': 'You are not assigned to this booking.'}, status=status.HTTP_403_FORBIDDEN)

        booking.status = 'completed'
        booking.end_time = timezone.now()
        booking.calculate_cost() # This method is in the model
        booking.save()
        return Response(BookingSerializer(booking).data)


class BookingReviewViewSet(viewsets.ModelViewSet):
    queryset = BookingReview.objects.all()
    serializer_class = BookingReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'customer':
            return BookingReview.objects.filter(booking__customer=user)
        return BookingReview.objects.all()

    def perform_create(self, serializer):
        booking_id = self.request.data.get('booking_id')
        try:
            booking = Booking.objects.get(id=booking_id, customer=self.request.user)
            if hasattr(booking, 'review'):
                raise serializers.ValidationError('Review for this booking already exists.')
            serializer.save(booking=booking)
        except Booking.DoesNotExist:
            raise serializers.ValidationError('Booking not found or you are not the customer.')