from rest_framework import serializers
from .models import Booking, BookingReview
from services.models import Service
from services.serializers import ServiceSerializer
from users.serializers import UserSerializer

class BookingSerializer(serializers.ModelSerializer):
    services = ServiceSerializer(many=True, read_only=True)
    technician = UserSerializer(read_only=True)
    customer = UserSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'customer', 'technician', 'services', 'status', 
            'customer_address', 'customer_phone', 'additional_notes',
            'start_time', 'end_time', 'client_approved_start', 
            'technician_approved_start', 'total_cost', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'customer', 'created_at', 'updated_at', 'start_time', 'end_time', 
            'client_approved_start', 'technician_approved_start', 'total_cost'
        ]

class BookingCreateSerializer(serializers.ModelSerializer):
    services = serializers.PrimaryKeyRelatedField(many=True, queryset=Service.objects.all())

    class Meta:
        model = Booking
        fields = ['services', 'customer_address', 'customer_phone', 'additional_notes']

class BookingUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ['technician', 'status'] # Allow updating technician and status

class BookingReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookingReview
        fields = '__all__'
        read_only_fields = ['booking', 'created_at']