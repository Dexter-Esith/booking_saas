from rest_framework import serializers
from .models import Booking


class BookingSerializer(serializers.ModelSerializer):
    """ჯავშნის სრული წარმოდგენა — AI-ს პასუხებისთვის"""
    staff_name = serializers.CharField(source='staff.name', read_only=True)
    service_name = serializers.CharField(source='service.name', read_only=True)
    service_duration = serializers.IntegerField(source='service.duration', read_only=True)
    service_price = serializers.DecimalField(
        source='service.price', max_digits=8, decimal_places=2, read_only=True
    )

    class Meta:
        model = Booking
        fields = [
            'id', 'booking_date', 'start_time', 'end_time',
            'staff_name', 'service_name', 'service_duration', 'service_price',
            'client_name', 'client_phone', 'status', 'notes', 'created_at',
        ]


class CreateBookingSerializer(serializers.Serializer):
    """create_booking tool-ის input validation"""
    business_id = serializers.UUIDField()
    staff_id = serializers.UUIDField()
    service_id = serializers.UUIDField()
    client_name = serializers.CharField(max_length=255)
    client_phone = serializers.CharField(max_length=20)
    client_social_id = serializers.CharField(max_length=255, required=False, allow_blank=True)
    booking_date = serializers.DateField()
    start_time = serializers.TimeField()
    notes = serializers.CharField(required=False, allow_blank=True)
