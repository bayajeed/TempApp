from django.contrib import admin
from .models import Booking, BookingReview

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'customer', 'technician', 'status', 'start_time', 'end_time', 'total_cost'
    )
    list_filter = ('status', 'technician')
    search_fields = ('customer__username', 'technician__username')
    readonly_fields = (
        'created_at', 'updated_at', 'start_time', 'end_time', 
        'client_approved_start', 'technician_approved_start', 'total_cost'
    )
    filter_horizontal = ('services',)

@admin.register(BookingReview)
class BookingReviewAdmin(admin.ModelAdmin):
    list_display = ('booking', 'rating', 'created_at')
    list_filter = ('rating',)
