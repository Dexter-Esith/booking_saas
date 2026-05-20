from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = [
        'client_name', 'staff', 'service', 'business',
        'booking_date', 'start_time', 'end_time', 'status'
    ]
    list_filter = ['business', 'status', 'booking_date']
    search_fields = ['client_name', 'client_phone', 'client_social_id']
    readonly_fields = ['id', 'end_time', 'created_at', 'updated_at']
    date_hierarchy = 'booking_date'
