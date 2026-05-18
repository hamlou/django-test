"""
BloodConnect -- Admin Panel Customization
"""
from django.contrib import admin
from .models import Donor, Hospital


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'blood_group', 'sex', 'city', 'phone',
        'availability', 'total_donations', 'is_eligible_display',
        'badge_tier', 'created_at'
    ]
    list_filter = ['blood_group', 'sex', 'city', 'availability']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'city', 'phone']
    list_editable = ['availability']
    readonly_fields = ['total_donations', 'last_donation_date', 'created_at']
    fieldsets = (
        ('Utilisateur', {'fields': ('user',)}),
        ('Informations Medicales', {'fields': ('blood_group', 'sex', 'date_of_birth')}),
        ('Coordonnees', {'fields': ('city', 'phone')}),
        ('Statut', {'fields': ('availability', 'total_donations', 'last_donation_date')}),
        ('Dates', {'fields': ('created_at',)}),
    )

    def is_eligible_display(self, obj):
        if obj.is_eligible:
            return 'Eligible'
        return f'{obj.days_until_eligible}j restants'
    is_eligible_display.short_description = 'Eligibilite'


@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'city', 'approval_number', 'phone',
        'is_validated', 'stock_status', 'created_at'
    ]
    list_filter = ['is_validated', 'city', 'stock_status']
    search_fields = ['name', 'city', 'approval_number']
    list_editable = ['is_validated', 'stock_status']
    readonly_fields = ['created_at']
    fieldsets = (
        ('Utilisateur', {'fields': ('user',)}),
        ('Informations', {'fields': ('name', 'address', 'city', 'approval_number', 'phone')}),
        ('Statut', {'fields': ('is_validated', 'stock_status')}),
        ('Dates', {'fields': ('created_at',)}),
    )
    actions = ['validate_hospitals']

    def validate_hospitals(self, request, queryset):
        count = queryset.update(is_validated=True)
        self.message_user(request, f'{count} hopital(aux) valide(s).')
    validate_hospitals.short_description = "Valider les hopitaux selectionnes"
