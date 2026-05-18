"""
BloodConnect -- Donations Admin
"""
from django.contrib import admin
from .models import UrgentRequest, Donation, RequestResponse


@admin.register(UrgentRequest)
class UrgentRequestAdmin(admin.ModelAdmin):
    list_display = [
        'hospital', 'blood_group', 'quantity_needed', 'quantity_fulfilled',
        'fulfillment_percentage', 'status', 'urgency', 'deadline', 'created_at'
    ]
    list_filter = ['status', 'blood_group', 'urgency']
    search_fields = ['hospital__name', 'description']
    list_editable = ['status', 'urgency']
    readonly_fields = ['created_at']


@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = [
        'donor', 'hospital', 'donation_date', 'is_verified',
        'verified_by', 'certificate_sent', 'created_at'
    ]
    list_filter = ['is_verified', 'certificate_sent', 'donation_date']
    search_fields = ['donor__user__username', 'hospital__name']
    list_editable = ['is_verified', 'certificate_sent']
    readonly_fields = ['created_at']
    actions = ['verify_donations']

    def verify_donations(self, request, queryset):
        count = queryset.update(is_verified=True, verified_by=request.user)
        self.message_user(request, f'{count} don(s) verifie(s).')
    verify_donations.short_description = "Verifier les dons selectionnes"


@admin.register(RequestResponse)
class RequestResponseAdmin(admin.ModelAdmin):
    list_display = ['donor', 'urgent_request', 'status', 'responded_at']
    list_filter = ['status']
    search_fields = ['donor__user__username']
