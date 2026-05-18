"""
BloodConnect — Account Forms
Handles donor registration, hospital registration, login, and profile editing.
"""
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from .models import Donor, Hospital, BLOOD_GROUP_CHOICES


class LoginForm(AuthenticationForm):
    """Custom login form with Bootstrap styling."""
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control', 'placeholder': "Nom d'utilisateur",
            'autofocus': True, 'id': 'id_login_username'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 'placeholder': 'Mot de passe',
            'id': 'id_login_password'
        })
    )


class DonorRegistrationForm(forms.ModelForm):
    """Registration form for new blood donors."""
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control', 'placeholder': "Nom d'utilisateur",
            'id': 'id_donor_username'
        })
    )
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control', 'placeholder': 'Prénom',
            'id': 'id_donor_first_name'
        })
    )
    last_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control', 'placeholder': 'Nom de famille',
            'id': 'id_donor_last_name'
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control', 'placeholder': 'Email',
            'id': 'id_donor_email'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 'placeholder': 'Mot de passe',
            'id': 'id_donor_password'
        })
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 'placeholder': 'Confirmer le mot de passe',
            'id': 'id_donor_password_confirm'
        })
    )

    class Meta:
        model = Donor
        fields = ['blood_group', 'sex', 'date_of_birth', 'city', 'phone']
        widgets = {
            'blood_group': forms.Select(attrs={'class': 'form-select', 'id': 'id_donor_blood_group'}),
            'sex': forms.Select(attrs={'class': 'form-select', 'id': 'id_donor_sex'}),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control', 'type': 'date', 'id': 'id_donor_dob'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ville',
                'id': 'id_donor_city'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Téléphone',
                'id': 'id_donor_phone'
            }),
        }

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Un compte avec cet email existe déjà.")
        return email

    def clean(self):
        cleaned = super().clean()
        pw = cleaned.get('password')
        pw2 = cleaned.get('password_confirm')
        if pw and pw2 and pw != pw2:
            self.add_error('password_confirm', 'Les mots de passe ne correspondent pas.')
        return cleaned

    def save(self, commit=True):
        from django.db import IntegrityError
        try:
            user = User.objects.create_user(
                username=self.cleaned_data['username'],
                email=self.cleaned_data['email'],
                password=self.cleaned_data['password'],
                first_name=self.cleaned_data['first_name'],
                last_name=self.cleaned_data['last_name'],
            )
        except IntegrityError:
            user = User.objects.get(username=self.cleaned_data['username'])
            return Donor.objects.filter(user=user).first()
            
        donor = super().save(commit=False)
        donor.user = user
        if commit:
            donor.save()
        return donor


class HospitalRegistrationForm(forms.ModelForm):
    """Registration form for hospitals."""
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control', 'placeholder': "Identifiant de connexion",
            'id': 'id_hospital_username'
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control', 'placeholder': 'Email institutionnel',
            'id': 'id_hospital_email'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 'placeholder': 'Mot de passe',
            'id': 'id_hospital_password'
        })
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 'placeholder': 'Confirmer le mot de passe',
            'id': 'id_hospital_password_confirm'
        })
    )

    class Meta:
        model = Hospital
        fields = ['name', 'address', 'city', 'approval_number', 'phone']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': "Nom de l'hôpital",
                'id': 'id_hospital_name'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': 'Adresse complète',
                'id': 'id_hospital_address'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ville',
                'id': 'id_hospital_city'
            }),
            'approval_number': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': "Numéro d'agrément",
                'id': 'id_hospital_approval'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Téléphone',
                'id': 'id_hospital_phone'
            }),
        }

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return username

    def clean_approval_number(self):
        number = self.cleaned_data['approval_number']
        if Hospital.objects.filter(approval_number=number).exists():
            raise forms.ValidationError("Ce numéro d'agrément est déjà enregistré.")
        return number

    def clean(self):
        cleaned = super().clean()
        pw = cleaned.get('password')
        pw2 = cleaned.get('password_confirm')
        if pw and pw2 and pw != pw2:
            self.add_error('password_confirm', 'Les mots de passe ne correspondent pas.')
        return cleaned

    def save(self, commit=True):
        from django.db import IntegrityError
        try:
            user = User.objects.create_user(
                username=self.cleaned_data['username'],
                email=self.cleaned_data['email'],
                password=self.cleaned_data['password'],
            )
        except IntegrityError:
            # Handle race condition for double submits
            user = User.objects.get(username=self.cleaned_data['username'])
            # We assume the hospital was also created by the first request
            return Hospital.objects.filter(user=user).first()
            
        hospital = super().save(commit=False)
        hospital.user = user
        hospital.is_validated = False  # Requires admin validation
        if commit:
            hospital.save()
        return hospital


class DonorProfileForm(forms.ModelForm):
    """Form for donors to update their profile."""
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'id': 'id_profile_first_name'})
    )
    last_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'id': 'id_profile_last_name'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'id': 'id_profile_email'})
    )

    class Meta:
        model = Donor
        fields = ['blood_group', 'sex', 'date_of_birth', 'city', 'phone', 'availability']
        widgets = {
            'blood_group': forms.Select(attrs={'class': 'form-select'}),
            'sex': forms.Select(attrs={'class': 'form-select'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'availability': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name
            self.fields['email'].initial = user.email

    def save(self, commit=True):
        donor = super().save(commit=False)
        user = donor.user
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        user.save()
        if commit:
            donor.save()
        return donor
