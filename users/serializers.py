from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'}, label="Confirm password")

    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'password2', 'phone', 'user_type', 
            'first_name', 'last_name', 'address', 'profile_picture', 'date_of_birth',
            # Technician fields (optional at registration)
            'specialization', 'experience_years', 'hourly_rate', 'license_number', 'certification'
        ]
        extra_kwargs = {
            'specialization': {'required': False},
            'experience_years': {'required': False},
            'hourly_rate': {'required': False},
            'license_number': {'required': False},
            'certification': {'required': False},
        }

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        
        # Make technician fields required if user_type is 'technician'
        if attrs.get('user_type') == 'technician':
            required_for_technician = ['specialization', 'experience_years', 'hourly_rate']
            for field in required_for_technician:
                if not attrs.get(field):
                    raise serializers.ValidationError({field: f"This field is required for technicians."})

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop('password2')
        user_type = validated_data.get('user_type', 'customer')
        
        technician_fields = [
            'specialization', 'experience_years', 'hourly_rate', 
            'license_number', 'certification'
        ]
        
        user_data = {k: v for k, v in validated_data.items() if k not in technician_fields}
        
        user = User.objects.create_user(**user_data)

        if user_type == 'technician':
            for field in technician_fields:
                if field in validated_data:
                    setattr(user, field, validated_data[field])
            user.save()
            
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'phone', 'first_name', 'last_name', 'user_type', 
            'address', 'profile_picture', 'date_of_birth', 'is_verified', 'created_at',
            # Technician fields
            'specialization', 'experience_years', 'hourly_rate', 'rating', 'total_jobs',
            'is_available', 'license_number', 'certification'
        ]
        read_only_fields = ['id', 'is_verified', 'created_at', 'rating', 'total_jobs', 'user_type']