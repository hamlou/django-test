"""
BloodConnect — Campaign Forms
"""
from django import forms
from .models import Campaign, TimeSlot
from accounts.models import BLOOD_GROUP_CHOICES


BLOOD_GROUP_CHECKBOXES = [(bg[0], bg[0]) for bg in BLOOD_GROUP_CHOICES]


class CampaignForm(forms.ModelForm):
    """Form for hospitals to create/edit donation campaigns."""
    target_blood_groups = forms.MultipleChoiceField(
        choices=BLOOD_GROUP_CHECKBOXES,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        label='Groupes sanguins ciblés',
        required=False,
    )

    class Meta:
        model = Campaign
        fields = ['name', 'description', 'date', 'location', 'city', 'target_blood_groups']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Nom de la campagne',
                'id': 'id_campaign_name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Description de la campagne',
                'id': 'id_campaign_description'
            }),
            'date': forms.DateInput(attrs={
                'class': 'form-control', 'type': 'date',
                'id': 'id_campaign_date'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Lieu exact',
                'id': 'id_campaign_location'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ville',
                'id': 'id_campaign_city'
            }),
        }


class TimeSlotForm(forms.ModelForm):
    """Form for adding time slots to campaigns."""

    class Meta:
        model = TimeSlot
        fields = ['start_time', 'end_time', 'capacity']
        widgets = {
            'start_time': forms.TimeInput(attrs={
                'class': 'form-control', 'type': 'time',
                'id': 'id_slot_start'
            }),
            'end_time': forms.TimeInput(attrs={
                'class': 'form-control', 'type': 'time',
                'id': 'id_slot_end'
            }),
            'capacity': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 1, 'placeholder': 'Capacité max',
                'id': 'id_slot_capacity'
            }),
        }
        labels = {
            'start_time': 'Heure de début',
            'end_time': 'Heure de fin',
            'capacity': 'Capacité',
        }
