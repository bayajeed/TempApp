from django.contrib import admin
from .models import Payment

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('booking', 'amount', 'payment_method', 'payment_status', 'paid_at')
    list_filter = ('payment_method', 'payment_status')
    search_fields = ('transaction_id',)
