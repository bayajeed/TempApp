from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'user_type', 'phone', 'is_verified', 'is_staff', 'specialization', 'is_available')
    list_filter = ('user_type', 'is_verified', 'is_staff', 'specialization', 'is_available')
    search_fields = ('username', 'email', 'phone', 'specialization')
    
    # Add all the fields to the fieldsets to make them editable
    fieldsets = UserAdmin.fieldsets + (
        ('User Role and Profile', {
            'fields': (
                'user_type', 'phone', 'address', 'profile_picture', 
                'date_of_birth', 'is_verified'
            )
        }),
        ('Technician Specifics', {
            'fields': (
                'specialization', 'experience_years', 'hourly_rate', 'rating', 
                'total_jobs', 'is_available', 'license_number', 'certification'
            )
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('User Role and Profile', {
            'fields': (
                'user_type', 'phone', 'address', 'profile_picture', 
                'date_of_birth', 'is_verified'
            )
        }),
    )