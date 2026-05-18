"""
BloodConnect -- Campaigns Admin
"""
from django.contrib import admin
from .models import Campaign, TimeSlot, Registration


class TimeSlotInline(admin.TabularInline):
    model = TimeSlot
    extra = 1


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ['name', 'hospital', 'date', 'location', 'city', 'is_active', 'created_at']
    list_filter = ['is_active', 'city', 'date']
    search_fields = ['name', 'hospital__name', 'city']
    list_editable = ['is_active']
    inlines = [TimeSlotInline]


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ['campaign', 'start_time', 'end_time', 'capacity', 'available_spots']
    list_filter = ['campaign']


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ['donor', 'slot', 'registered_at', 'status', 'attended']
    list_filter = ['status', 'attended']
    search_fields = ['donor__user__username', 'slot__campaign__name']
    list_editable = ['status']
