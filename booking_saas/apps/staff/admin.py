from django.contrib import admin
from .models import Staff, Schedule


class ScheduleInline(admin.TabularInline):
    model = Schedule
    extra = 1


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ['name', 'role', 'business', 'email', 'is_active']
    list_filter = ['business', 'is_active']
    search_fields = ['name', 'email']
    inlines = [ScheduleInline]


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ['staff', 'weekday', 'start_time', 'end_time']
    list_filter = ['business', 'weekday']
