from django.contrib import admin
from .models import Business, BusinessCategory, Subscription


@admin.register(BusinessCategory)
class BusinessCategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


class SubscriptionInline(admin.StackedInline):
    model = Subscription
    extra = 0


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'email', 'phone', 'is_active', 'created_at']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'email']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [SubscriptionInline]


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['business', 'plan', 'messages_used', 'messages_limit', 'valid_until', 'is_active']
    list_filter = ['plan', 'is_active']
