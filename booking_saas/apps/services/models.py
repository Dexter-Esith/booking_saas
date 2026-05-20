import uuid
from django.db import models
from apps.businesses.models import Business
from apps.staff.models import Staff


class Service(models.Model):
    """
    მომსახურება — ადმინი თვითონ წერს სახელს, ფასს და ხანგრძლივობას.

    მაგალითები:
      სოლარიუმი 5 წთ   → duration=5,  price=3.00
      სოლარიუმი 10 წთ  → duration=10, price=5.00
      თმის შეჭრა კაცი  → duration=25, price=20.00
      თმის შეჭრა ქალი  → duration=60, price=45.00

    duration-ი გამოიყენება ჯავშნის end_time-ის ავტომატური გამოთვლისთვის:
      end_time = start_time + duration
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=255, verbose_name="სახელი")
    description = models.TextField(blank=True, verbose_name="აღწერა")
    duration = models.IntegerField(verbose_name="ხანგრძლივობა (წუთი)",
                                   help_text="ადმინი წერს — 5, 25, 30, 60...")
    price = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="ფასი (₾)")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'services'
        verbose_name = 'სერვისი'
        verbose_name_plural = 'სერვისები'

    def __str__(self):
        return f"{self.name} ({self.duration} წთ) — {self.business.name}"


class StaffService(models.Model):
    """
    რომელი სპეციალისტი რომელ სერვისს სთავაზობს.
    მაგ: მასტერი მარიამი — თმის შეჭრა, შეღებვა (მაგრამ არა მანიკური).
    """
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='staff_services')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='staff_services')
    business = models.ForeignKey(Business, on_delete=models.CASCADE)  # სწრაფი ფილტრაცია

    class Meta:
        db_table = 'staff_services'
        unique_together = ['staff', 'service']
        verbose_name = 'სტაფი → სერვისი'
        verbose_name_plural = 'სტაფი → სერვისები'

    def __str__(self):
        return f"{self.staff.name} → {self.service.name}"
