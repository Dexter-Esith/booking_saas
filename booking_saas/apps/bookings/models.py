import uuid
from datetime import datetime, timedelta
from django.db import models
from apps.businesses.models import Business
from apps.staff.models import Staff
from apps.services.models import Service


class Booking(models.Model):
    STATUS_CONFIRMED = 'confirmed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_COMPLETED = 'completed'

    STATUS_CHOICES = [
        (STATUS_CONFIRMED, 'დადასტურებული'),
        (STATUS_CANCELLED, 'გაუქმებული'),
        (STATUS_COMPLETED, 'დასრულებული'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # business — ᲙᲠᲘᲢᲘᲙᲣᲚᲘ: multi-tenant იზოლაცია
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='bookings')
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='bookings')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='bookings')

    # კლიენტის ინფო
    client_name = models.CharField(max_length=255, verbose_name="კლიენტის სახელი")
    client_phone = models.CharField(max_length=20, verbose_name="ტელეფონი")
    # AI-სთვის — სოც.ქსელის ID-ით ვპოულობთ კლიენტის ჯავშნებს (get_active_bookings tool)
    client_social_id = models.CharField(
        max_length=255, blank=True, db_index=True,
        help_text="Facebook/WhatsApp user ID — AI-სთვის"
    )

    # დრო — end_time ავტომატურად გამოითვლება service.duration-იდან
    booking_date = models.DateField(verbose_name="თარიღი")
    start_time = models.TimeField(verbose_name="დაწყება")
    end_time = models.TimeField(verbose_name="დასრულება", editable=False)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_CONFIRMED)
    notes = models.TextField(blank=True, verbose_name="შენიშვნა")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'bookings'
        # ერთი სპეციალისტი ვერ ექნება ორ ჯავშანს ერთ დროს
        unique_together = ['staff', 'booking_date', 'start_time']
        ordering = ['booking_date', 'start_time']
        verbose_name = 'ჯავშანი'
        verbose_name_plural = 'ჯავშნები'

    def save(self, *args, **kwargs):
        # end_time ავტომატურად = start_time + service.duration
        start_dt = datetime.combine(self.booking_date, self.start_time)
        end_dt = start_dt + timedelta(minutes=self.service.duration)
        self.end_time = end_dt.time()
        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"{self.client_name} → {self.staff.name} | "
            f"{self.service.name} | {self.booking_date} {self.start_time}"
        )
