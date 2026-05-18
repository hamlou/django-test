from django.db import models
from accounts.models import Hospital, Donor
from datetime import date

REG_STATUS_CHOICES = [
    ('pending', 'En attente'),
    ('confirmed', 'Confirmee'),
    ('cancelled', 'Annulee'),
]


class Campaign(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='campaigns')
    name = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateField()
    location = models.CharField(max_length=300)
    city = models.CharField(max_length=100)
    target_blood_groups = models.JSONField(default=list)
    banner = models.ImageField(upload_to='campaign_banners/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date']

    def __str__(self):
        return f"{self.name} -- {self.city} ({self.date})"


class TimeSlot(models.Model):
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='slots')
    start_time = models.TimeField()
    end_time = models.TimeField()
    capacity = models.PositiveIntegerField()

    @property
    def available_spots(self):
        return self.capacity - self.registrations.exclude(status='cancelled').count()

    @property
    def is_full(self):
        return self.available_spots <= 0

    def __str__(self):
        return f"{self.campaign.name} -- {self.start_time}-{self.end_time}"


class Registration(models.Model):
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='registrations')
    slot = models.ForeignKey(TimeSlot, on_delete=models.CASCADE, related_name='registrations')
    registered_at = models.DateTimeField(auto_now_add=True)
    attended = models.BooleanField(null=True, blank=True)
    # 3-state status replaces the old cancelled boolean
    status = models.CharField(max_length=20, choices=REG_STATUS_CHOICES, default='pending')
    reminder_sent = models.BooleanField(default=False)

    class Meta:
        unique_together = ('donor', 'slot')

    @property
    def cancelled(self):
        """Backward-compatible property."""
        return self.status == 'cancelled'

    @property
    def is_confirmed(self):
        return self.status == 'confirmed'

    @property
    def status_label(self):
        return dict(REG_STATUS_CHOICES).get(self.status, self.status)

    def __str__(self):
        return f"{self.donor} @ {self.slot}"
