import uuid
from django.db import models


class BusinessCategory(models.Model):
    """
    ბიზნესის კატეგორია.
    მაგ: სალონი, სოლარიუმი, კლინიკა, ფიტნეს-დარბაზი...
    """
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = 'business_categories'
        verbose_name = 'კატეგორია'
        verbose_name_plural = 'კატეგორიები'

    def __str__(self):
        return self.name


class Business(models.Model):
    """
    Multi-tenant სისტემის საფუძველი.
    ყველა სხვა მოდელი business-ს უკავშირდება — ეს გვაძლევს მონაცემების იზოლაციას.
    კლინიკა A ვერასოდეს ნახავს სალონი B-ს მონაცემებს.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        BusinessCategory, on_delete=models.SET_NULL,
        null=True, related_name='businesses'
    )
    name = models.CharField(max_length=255, verbose_name="სახელი")
    slug = models.SlugField(unique=True, help_text="URL-სთვის, მაგ: salon-mariam")
    email = models.EmailField(verbose_name="ელ-ფოსტა")
    phone = models.CharField(max_length=20, verbose_name="ტელეფონი")
    address = models.TextField(blank=True, verbose_name="მისამართი")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'businesses'
        verbose_name = 'ბიზნესი'
        verbose_name_plural = 'ბიზნესები'

    def __str__(self):
        return self.name


class Subscription(models.Model):
    """
    ბიზნესის გამოწერა — რომელ პაკეტზეა და რამდენი მესიჯი დარჩა.
    მონეტიზაციის მოდელი ა: ყოველთვიური პაკეტები.
    """
    PLAN_STANDARD = 'standard'
    PLAN_PREMIUM = 'premium'
    PLAN_CHOICES = [
        (PLAN_STANDARD, 'Standard — 150₾/თვე, 1000 მესიჯი'),
        (PLAN_PREMIUM, 'Premium — 300₾/თვე, 3000 მესიჯი'),
    ]

    business = models.OneToOneField(
        Business, on_delete=models.CASCADE, related_name='subscription'
    )
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default=PLAN_STANDARD)
    messages_limit = models.IntegerField(default=1000)
    messages_used = models.IntegerField(default=0)
    valid_until = models.DateField()
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'subscriptions'
        verbose_name = 'გამოწერა'
        verbose_name_plural = 'გამოწერები'

    @property
    def messages_remaining(self):
        return self.messages_limit - self.messages_used

    @property
    def is_limit_reached(self):
        return self.messages_used >= self.messages_limit

    def __str__(self):
        return f"{self.business.name} — {self.get_plan_display()}"
