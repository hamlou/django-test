from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from datetime import date
from datetime import date

class Categorie(models.Model):
    TYPE_CHOICES = [
        ('Alimentaire', 'Alimentaire'),
        ('Meuble', 'Meuble'),
        ('Sanitaire', 'Sanitaire'),
        ('Vaisselle', 'Vaisselle'),
        ('Vêtement', 'Vêtement'),
        ('Jouets', 'Jouets'),
        ('Linge de Maison', 'Linge de Maison'),
        ('Bijoux', 'Bijoux'),
        ('Décor', 'Décor'),
        ('Immobilier', 'Immobilier'),
        ('Linge', 'Linge'),
        ('ParaPharmacie', 'ParaPharmacie'),
        ('Electroménager', 'Electroménager'),
        ('Tapis', 'Tapis'),
        ('Frais', 'Frais'),
    ]
    name = models.CharField(max_length=50, choices=TYPE_CHOICES, default='Alimentaire')

    def __str__(self):
        return self.name

class Fournisseur(models.Model):
    nom = models.CharField(max_length=100)
    adresse = models.TextField()
    email = models.EmailField()
    telephone = models.CharField(max_length=20)
    site_web = models.URLField(blank=True)
    pays = models.CharField(max_length=50, default='Tunisie')

    def __str__(self):
        return f"{self.nom} ({self.pays})"

class Produit(models.Model):
    TYPE_CHOICES = [
        ('standard', 'Standard'),
        ('premium', 'Premium'),
        ('reconditionne', 'Reconditionné'),
        ('garantie', 'Avec Garantie'),
        ('promo', 'En Promotion'),
        ('epuise', 'Épuisé'),
    ]
    libelle = models.CharField(max_length=100)
    description = models.TextField(default='Non définie')
    prix = models.DecimalField(max_digits=10, decimal_places=3)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='standard')
    stock = models.PositiveIntegerField(default=0)
    date_ajout = models.DateTimeField(auto_now_add=True)
    Img = models.ImageField(blank=True)
    categorie = models.ForeignKey(Categorie, on_delete=models.CASCADE, null=True)
    fournisseur = models.ForeignKey(Fournisseur, on_delete=models.CASCADE, null=True)

    def __str__(self):
        return f"{self.libelle} - {self.prix} TND"

class ProduitNC(Produit):
    Duree_garantie = models.CharField(max_length=100)

    def __str__(self):
        return super().__str__() + f" - Garantie: {self.Duree_garantie}"

class Livreur(models.Model):
    STATUS_CHOICES = [
        ('actif', 'Actif'),
        ('inactif', 'Inactif'),
    ]
    nom = models.CharField(max_length=100)
    telephone = models.CharField(max_length=20)
    vehicule = models.CharField(max_length=100, blank=True)
    etat = models.CharField(max_length=10, choices=STATUS_CHOICES, default='actif')

    def __str__(self):
        return f"{self.nom} ({self.vehicule}) - {self.etat}"

class Commande(models.Model):
    ETAT_CHOICES = [
        ('en_attente', 'Panier'),
        ('soumise', 'En attente de validation'),
        ('confirmee', 'Confirmée'),
        ('expediee', 'Expédiée'),
        ('livree', 'Livrée'),
        ('annulee', 'Annulée'),
    ]
    client = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    dateCde = models.DateField(null=True, default=date.today)
    totalCde = models.DecimalField(max_digits=10, decimal_places=3, editable=True, default=0)
    telephone = models.CharField(max_length=20, blank=True, null=True)
    etat = models.CharField(max_length=20, choices=ETAT_CHOICES, default='en_attente')
    livreur = models.ForeignKey('Livreur', on_delete=models.SET_NULL, null=True, blank=True)
    produits = models.ManyToManyField(Produit, through='CommandeLigne')

    def recalculate_total(self):
        """Recalculate total sum based on order lines"""
        total = sum(ligne.sous_total for ligne in self.lignes.all())
        self.totalCde = total
        self.save(update_fields=['totalCde'])

    def __str__(self):
        return f"Commande du {self.dateCde} - Total: {self.totalCde}"


class CommandeLigne(models.Model):
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='lignes')
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.PositiveIntegerField(default=1)
    sous_total = models.DecimalField(max_digits=10, decimal_places=3, default=0)

    def save(self, *args, **kwargs):
        self.sous_total = self.produit.prix * self.quantite
        super().save(*args, **kwargs)
        # Update parent order total
        self.commande.recalculate_total()

    def __str__(self):
        return f"{self.quantite}x {self.produit.libelle}"
