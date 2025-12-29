from django.db import models
from users.models import User
from services.models import Service
from django.utils import timezone

class Booking(models.Model):
    STATUS_CHOICES = (
        ('requested', 'Requested'),
        ('assigned', 'Assigned'),
        ('en_route', 'En Route'),
        ('on_site', 'On Site'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings', limit_choices_to={'user_type': 'customer'})
    technician = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_bookings', limit_choices_to={'user_type': 'technician'})
    services = models.ManyToManyField(Service, related_name='bookings')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='requested')
    
    customer_address = models.TextField()
    customer_phone = models.CharField(max_length=15)
    additional_notes = models.TextField(blank=True)
    
    # Timing and Approval
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    client_approved_start = models.BooleanField(default=False)
    technician_approved_start = models.BooleanField(default=False)
    
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Booking #{self.id} for {self.customer.username} - Status: {self.get_status_display()}"

    def calculate_cost(self):
        if self.start_time and self.end_time and self.technician and self.technician.hourly_rate:
            duration = self.end_time - self.start_time
            duration_hours = duration.total_seconds() / 3600
            self.total_cost = round(duration_hours * float(self.technician.hourly_rate), 2)
            self.save()
        return self.total_cost

class BookingReview(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='review')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Review for Booking #{self.booking.id} - {self.rating} stars"