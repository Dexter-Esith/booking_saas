import uuid
from django.db import models
from apps.businesses.models import Business


WEEKDAYS = [
    (0, 'ორშაბათი'),
    (1, 'სამშაბათი'),
    (2, 'ოთხშაბათი'),
    (3, 'ხუთშაბათი'),
    (4, 'პარასკევი'),
    (5, 'შაბათი'),
    (6, 'კვირა'),
]


class Staff(models.Model):
    """
    სპეციალისტი — კლინიკაში ექიმი, სალონში მასტერი, სოლარიუმში ოპერატორი.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='staff')
    name = models.CharField(max_length=255, verbose_name="სახელი")
    role = models.CharField(max_length=255, verbose_name="როლი/სპეციალობა",
                            help_text="მაგ: ექიმი, პარიკმახერი, კოსმეტოლოგი")
    email = models.EmailField(verbose_name="ელ-ფოსტა",
                              help_text="ჯავშნის შეტყობინება ამ მეილზე მოვა")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'staff'
        verbose_name = 'სპეციალისტი'
        verbose_name_plural = 'სპეციალისტები'

    def __str__(self):
        return f"{self.name} ({self.role}) — {self.business.name}"


class Schedule(models.Model):
    """
    სპეციალისტის სამუშაო განრიგი კვირის მიხედვით.
    მაგ: ორშაბათი 10:00 — 18:00.
    slot_duration არ გვაქვს — ის სერვისზეა მიბმული (Service.duration).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='schedules')
    business = models.ForeignKey(Business, on_delete=models.CASCADE)  # სწრაფი ფილტრაცია
    weekday = models.IntegerField(choices=WEEKDAYS, verbose_name="კვირის დღე")
    start_time = models.TimeField(verbose_name="სამუშაო დაწყება")
    end_time = models.TimeField(verbose_name="სამუშაო დასრულება")

    class Meta:
        db_table = 'schedules'
        unique_together = ['staff', 'weekday']
        verbose_name = 'განრიგი'
        verbose_name_plural = 'განრიგები'

    def __str__(self):
        return f"{self.staff.name} — {self.get_weekday_display()} {self.start_time}–{self.end_time}"
