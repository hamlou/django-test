from django.db import models
from django.utils import timezone
from accounts.models import Donor, Hospital, BLOOD_GROUP_CHOICES
from datetime import date

URGENCY_CHOICES = [
    ('normal', 'Normal'),
    ('urgent', 'Urgent'),
    ('critical', 'Critique'),
]


def has_donated_this_month(donor, check_date=None):
    """
    Check if a donor has already donated in the same month as check_date.
    Returns (has_donated: bool, existing_donation: Donation or None)
    """
    if check_date is None:
        check_date = date.today()
    
    month_start = date(check_date.year, check_date.month, 1)
    if check_date.month == 12:
        month_end = date(check_date.year + 1, 1, 1)
    else:
        month_end = date(check_date.year, check_date.month + 1, 1)
    
    from donations.models import Donation
    existing_donation = Donation.objects.filter(
        donor=donor,
        donation_date__gte=month_start,
        donation_date__lt=month_end
    ).first()
    
    return (existing_donation is not None, existing_donation)


class UrgentRequest(models.Model):
    STATUS_CHOICES = [('open', 'Ouvert'), ('fulfilled', 'Satisfait'), ('closed', 'Ferme')]
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='urgent_requests')
    blood_group = models.CharField(max_length=3, choices=BLOOD_GROUP_CHOICES)
    quantity_needed = models.PositiveIntegerField(help_text='Nombre de poches de sang')
    quantity_fulfilled = models.PositiveIntegerField(default=0)
    deadline = models.DateTimeField()
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    # 3-level urgency replaces the old is_critical boolean
    urgency = models.CharField(max_length=20, choices=URGENCY_CHOICES, default='normal')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-urgency', 'deadline']
        indexes = [models.Index(fields=['status', 'blood_group'])]

    @property
    def is_critical(self):
        """Backward-compatible property."""
        return self.urgency == 'critical'

    @property
    def fulfillment_percentage(self):
        if self.quantity_needed == 0:
            return 0
        return min(100, int((self.quantity_fulfilled / self.quantity_needed) * 100))

    @property
    def hours_remaining(self):
        delta = self.deadline - timezone.now()
        return max(0, int(delta.total_seconds() / 3600))

    @property
    def urgency_badge_class(self):
        """Return CSS class for urgency-level badges."""
        return {
            'normal': 'badge-normal',
            'urgent': 'badge-urgent',
            'critical': 'badge-critical',
        }.get(self.urgency, 'badge-normal')

    @property
    def urgency_label(self):
        return dict(URGENCY_CHOICES).get(self.urgency, self.urgency)

    def __str__(self):
        return f"[{self.blood_group}] {self.hospital.name} -- {self.quantity_needed} poches"


class Donation(models.Model):
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='donations')
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    urgent_request = models.ForeignKey(UrgentRequest, null=True, blank=True, on_delete=models.SET_NULL)
    donation_date = models.DateField()
    notes = models.TextField(blank=True)
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey('auth.User', null=True, blank=True, on_delete=models.SET_NULL, related_name='verified_donations')
    certificate_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-donation_date']

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        donor = self.donor
        donor.last_donation_date = self.donation_date
        donor.total_donations = donor.donations.filter(is_verified=True).count()
        donor.save(update_fields=['last_donation_date', 'total_donations'])

    def __str__(self):
        return f"{self.donor} -> {self.hospital.name} le {self.donation_date}"


class RequestResponse(models.Model):
    STATUS = [('pending', 'En attente'), ('confirmed', 'Confirme'), ('cancelled', 'Annule')]
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE)
    urgent_request = models.ForeignKey(UrgentRequest, on_delete=models.CASCADE, related_name='responses')
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    responded_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ('donor', 'urgent_request')

    def __str__(self):
        return f"{self.donor} -> {self.urgent_request} [{self.status}]"
