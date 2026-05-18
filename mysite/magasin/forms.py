from django.forms import ModelForm
from django import forms
from .models import Produit, Fournisseur, Commande, CommandeLigne
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class UserRegistrationForm(UserCreationForm):
    first_name = forms.CharField(label='Prénom', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre prénom'}))
    last_name = forms.CharField(label='Nom', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre nom'}))
    email = forms.EmailField(label='Adresse e-mail', widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@exemple.com'}))
    
    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('first_name', 'last_name', 'email')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom d\'utilisateur'}),
        }


class ProduitForm(ModelForm):
    class Meta:
        model = Produit
        fields = "__all__"
        widgets = {
            'libelle': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du produit'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description détaillée'}),
            'prix': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001'}),
            'type': forms.Select(attrs={'class': 'form-control'}),
            'Img': forms.FileInput(attrs={'class': 'form-control-file'}),
            'categorie': forms.Select(attrs={'class': 'form-control'}),
            'fournisseur': forms.Select(attrs={'class': 'form-control'}),
        }

class FournisseurForm(ModelForm):
    class Meta:
        model = Fournisseur
        fields = "__all__"
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de la société'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Adresse complète'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'contact@societe.com'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Numéro de téléphone'}),
        }

class CommandeForm(ModelForm):
    class Meta:
        model = Commande
        fields = ['telephone']
        widgets = {
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre numéro de téléphone'}),
        }

from django.forms import inlineformset_factory

CommandeLigneFormSet = inlineformset_factory(
    Commande,
    CommandeLigne,
    fields=['produit', 'quantite'],
    extra=1,
    can_delete=True,
    widgets={
        'produit': forms.Select(attrs={'class': 'form-control'}),
        'quantite': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
    }
)
