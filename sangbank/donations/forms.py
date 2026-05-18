"""
BloodConnect -- Donation Forms
"""
from django import forms
from django.utils import timezone
from .models import UrgentRequest, Donation, URGENCY_CHOICES
from accounts.models import Donor, BLOOD_GROUP_CHOICES


class UrgentRequestForm(forms.ModelForm):
    """Form for hospitals to create/edit urgent blood requests."""

    class Meta:
        model = UrgentRequest
        fields = ['blood_group', 'quantity_needed', 'deadline', 'description', 'urgency']
        widgets = {
            'blood_group': forms.Select(attrs={
                'class': 'form-select', 'id': 'id_request_blood_group'
            }),
            'quantity_needed': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 1, 'placeholder': 'Nombre de poches',
                'id': 'id_request_quantity'
            }),
            'deadline': forms.DateTimeInput(attrs={
                'class': 'form-control', 'type': 'datetime-local',
                'id': 'id_request_deadline'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 4,
                'placeholder': 'Description de la situation (bloc operatoire, accident, etc.)',
                'id': 'id_request_description'
            }),
            'urgency': forms.Select(attrs={
                'class': 'form-select', 'id': 'id_request_urgency'
            }),
        }
        labels = {
            'blood_group': 'Groupe sanguin requis',
            'quantity_needed': 'Quantite (poches)',
            'deadline': 'Date limite',
            'description': 'Description',
            'urgency': "Niveau d'urgence",
        }

    def clean_deadline(self):
        deadline = self.cleaned_data['deadline']
        if deadline and deadline <= timezone.now():
            raise forms.ValidationError("La date limite doit etre dans le futur.")
        return deadline

    def clean_quantity_needed(self):
        qty = self.cleaned_data['quantity_needed']
        if qty < 1:
            raise forms.ValidationError("La quantite doit etre au moins 1.")
        return qty


class DonationForm(forms.ModelForm):
    """Form for hospitals to register a completed donation."""
    donor_username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': "Nom d'utilisateur du donneur",
            'id': 'id_donation_donor',
            'list': 'donor-list',
        }),
        label="Donneur"
    )

    class Meta:
        model = Donation
        fields = ['donation_date', 'notes']
        widgets = {
            'donation_date': forms.DateInput(attrs={
                'class': 'form-control', 'type': 'date',
                'id': 'id_donation_date'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Notes (optionnel)',
                'id': 'id_donation_notes'
            }),
        }
        labels = {
            'donation_date': 'Date du don',
            'notes': 'Notes',
        }

    def __init__(self, *args, **kwargs):
        self.hospital = kwargs.pop('hospital', None)
        super().__init__(*args, **kwargs)

    def clean_donor_username(self):
        username = self.cleaned_data['donor_username']
        try:
            donor = Donor.objects.get(user__username=username)
        except Donor.DoesNotExist:
            raise forms.ValidationError("Aucun donneur trouve avec ce nom d'utilisateur.")
        
        # Check if donor already donated this month
        donation_date = self.cleaned_data.get('donation_date') or timezone.now().date()
        from .models import has_donated_this_month
        
        # For edit mode, we need to exclude the current instance
        existing_donation = None
        month_start = date(donation_date.year, donation_date.month, 1)
        if donation_date.month == 12:
            month_end = date(donation_date.year + 1, 1, 1)
        else:
            month_end = date(donation_date.year, donation_date.month + 1, 1)
        
        from .models import Donation
        existing_donation = Donation.objects.filter(
            donor=donor,
            donation_date__gte=month_start,
            donation_date__lt=month_end
        ).exclude(pk=self.instance.pk if self.instance.pk else None).first()
        
        if existing_donation:
            raise forms.ValidationError(
                f"Ce donneur a deja fait un don ce mois-ci le {existing_donation.donation_date.strftime('%d/%m/%Y')} "
                f"a {existing_donation.hospital.name}. Un donneur ne peut donner qu'une fois par mois."
            )
        
        return username

    def save(self, commit=True):
        donation = super().save(commit=False)
        donor = Donor.objects.get(user__username=self.cleaned_data['donor_username'])
        donation.donor = donor
        if commit:
            donation.save()
        return donation
