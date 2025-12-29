from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import ServiceCategory, ServiceSubCategory, Service
from .serializers import ServiceCategorySerializer, ServiceSubCategorySerializer, ServiceSerializer

class ServiceCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ServiceCategory.objects.filter(is_active=True)
    serializer_class = ServiceCategorySerializer
    permission_classes = [IsAuthenticated]

class ServiceSubCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ServiceSubCategory.objects.filter(is_active=True)
    serializer_class = ServiceSubCategorySerializer
    permission_classes = [IsAuthenticated]

class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Service.objects.filter(is_active=True)
    serializer_class = ServiceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        sub_category_id = self.request.query_params.get('sub_category', None)
        if sub_category_id:
            queryset = queryset.filter(sub_category_id=sub_category_id)
        return queryset