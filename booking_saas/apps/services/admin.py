from django.contrib import admin
from .models import Service, StaffService


class StaffServiceInline(admin.TabularInline):
    model = StaffService
    extra = 1


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'business', 'duration', 'price', 'is_active']
    list_filter = ['business', 'is_active']
    search_fields = ['name']
    inlines = [StaffServiceInline]


@admin.register(StaffService)
class StaffServiceAdmin(admin.ModelAdmin):
    list_display = ['staff', 'service', 'business']
    list_filter = ['business']
