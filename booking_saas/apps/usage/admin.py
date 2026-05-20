from django.contrib import admin
from .models import UsageLog


@admin.register(UsageLog)
class UsageLogAdmin(admin.ModelAdmin):
    list_display = ['business', 'log_type', 'tokens_used', 'estimated_cost', 'timestamp']
    list_filter = ['business', 'log_type']
    readonly_fields = ['id', 'timestamp']
    date_hierarchy = 'timestamp'
