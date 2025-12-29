from rest_framework import serializers
from .models import ServiceCategory, ServiceSubCategory, Service

class ServiceSubCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceSubCategory
        fields = ['id', 'name', 'description']

class ServiceCategorySerializer(serializers.ModelSerializer):
    sub_categories = ServiceSubCategorySerializer(many=True, read_only=True)

    class Meta:
        model = ServiceCategory
        fields = ['id', 'name', 'description', 'icon', 'sub_categories']

class ServiceSerializer(serializers.ModelSerializer):
    sub_category = ServiceSubCategorySerializer(read_only=True)

    class Meta:
        model = Service
        fields = [
            'id', 'name', 'description', 'base_price', 'estimated_duration', 
            'image', 'sub_category'
        ]