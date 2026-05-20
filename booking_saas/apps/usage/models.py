import uuid
from django.db import models
from apps.businesses.models import Business


class UsageLog(models.Model):
    """
    ხარჯების აღრიცხვა — ბიზნესების მიხედვით.

    OpenAI და Meta პირდაპირ ჩვენ გამოგვიწერენ ინვოისს (ჩვენი ერთიანი ანგარიში).
    ამ ცხრილი გვეხმარება დავადგინოთ: ვინ რამდენი გახარჯა?

    TYPE_OPENAI    → ტოკენები (AI-ს ყოველი პასუხი)
    TYPE_META_CONV → Meta conversation (24-საათიანი ფანჯარა, ჯერ ერთხელ ითვლება)
    """
    TYPE_OPENAI = 'openai'
    TYPE_META_CONV = 'meta_conversation'

    TYPE_CHOICES = [
        (TYPE_OPENAI, 'OpenAI ტოკენები'),
        (TYPE_META_CONV, 'Meta Conversation (24h)'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='usage_logs')
    log_type = models.CharField(max_length=20, choices=TYPE_CHOICES)

    # OpenAI-სთვის
    tokens_used = models.IntegerField(default=0, help_text="prompt + completion ტოკენები")

    # ფასი ცენტებში (0.01 USD სიზუსტით)
    estimated_cost = models.DecimalField(
        max_digits=8, decimal_places=4, default=0,
        help_text="დაახლოებითი ღირებულება USD ცენტებში"
    )

    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'usage_logs'
        verbose_name = 'გამოყენების ლოგი'
        verbose_name_plural = 'გამოყენების ლოგები'
        indexes = [
            # სწრაფი ფილტრაცია ბიზნეს + თარიღის მიხედვით (თვიური ჯამისთვის)
            models.Index(fields=['business', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.business.name} | {self.get_log_type_display()} | {self.timestamp:%Y-%m-%d %H:%M}"
