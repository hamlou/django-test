from django.db import models
from django.contrib.auth.models import User
from datetime import date, timedelta
from django.utils import timezone

BLOOD_GROUP_CHOICES = [
    ('A+', 'A+'), ('A-', 'A-'),
    ('B+', 'B+'), ('B-', 'B-'),
    ('AB+', 'AB+'), ('AB-', 'AB-'),
    ('O+', 'O+'), ('O-', 'O-'),
]

COMPATIBILITY = {
    'O-':  ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+'],
    'O+':  ['O+', 'A+', 'B+', 'AB+'],
    'A-':  ['A-', 'A+', 'AB-', 'AB+'],
    'A+':  ['A+', 'AB+'],
    'B-':  ['B-', 'B+', 'AB-', 'AB+'],
    'B+':  ['B+', 'AB+'],
    'AB-': ['AB-', 'AB+'],
    'AB+': ['AB+'],
}

# Reverse compatibility: who can donate TO a given group
CAN_RECEIVE_FROM = {}
for donor_bg, recipients in COMPATIBILITY.items():
    for recipient_bg in recipients:
        CAN_RECEIVE_FROM.setdefault(recipient_bg, []).append(donor_bg)

AVAILABILITY_CHOICES = [
    ('available', 'Disponible'),
    ('unavailable', 'Temporairement indisponible'),
    ('traveling', 'En deplacement / Occupe'),
]

STOCK_STATUS_CHOICES = [
    ('stable', 'Stock Stable'),
    ('low', 'Stock Bas'),
    ('critical', 'Stock Critique'),
]


class Donor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='donor')
    blood_group = models.CharField(max_length=3, choices=BLOOD_GROUP_CHOICES)
    sex = models.CharField(max_length=1, choices=[('M', 'Male'), ('F', 'Female')])
    date_of_birth = models.DateField()
    city = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    # Availability replaces old is_active_donor boolean
    availability = models.CharField(max_length=20, choices=AVAILABILITY_CHOICES, default='available')
    last_donation_date = models.DateField(null=True, blank=True)
    total_donations = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['blood_group', 'city'])]

    @property
    def is_active_donor(self):
        """Backward-compatible property: True if availability is 'available'."""
        return self.availability == 'available'

    @property
    def next_eligible_date(self):
        if not self.last_donation_date:
            return None
        days = 56 if self.sex == 'M' else 84
        return self.last_donation_date + timedelta(days=days)

    @property
    def is_eligible(self):
        if not self.next_eligible_date:
            return True
        return date.today() >= self.next_eligible_date

    @property
    def days_until_eligible(self):
        if self.is_eligible:
            return 0
        return (self.next_eligible_date - date.today()).days

    @property
    def age(self):
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )

    @property
    def badge_tier(self):
        n = self.total_donations
        if n == 0: return 'Nouveau'
        if n < 5: return 'Bronze'
        if n < 10: return 'Argent'
        if n < 20: return 'Or'
        return 'Platine'

    @property
    def availability_display(self):
        return dict(AVAILABILITY_CHOICES).get(self.availability, self.availability)

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.blood_group})"


class Hospital(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='hospital')
    name = models.CharField(max_length=200)
    address = models.TextField()
    city = models.CharField(max_length=100)
    approval_number = models.CharField(max_length=50, unique=True)
    phone = models.CharField(max_length=20)
    is_validated = models.BooleanField(default=False)
    logo = models.ImageField(upload_to='hospital_logos/', null=True, blank=True)
    stock_status = models.CharField(max_length=20, choices=STOCK_STATUS_CHOICES, default='stable')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def stock_display(self):
        return dict(STOCK_STATUS_CHOICES).get(self.stock_status, self.stock_status)

    def __str__(self):
        return f"{self.name} ({self.city})"
