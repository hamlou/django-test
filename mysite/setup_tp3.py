import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from magasin.models import Categorie, Fournisseur, Produit, ProduitNC, Commande

# Create categories
cat_names = ['Immobilier', 'Meuble', 'Vêtement', 'Linge', 'ParaPharmacie', 'Electroménager', 'Tapis', 'Frais', 'Alimentaire']
cats = {}
for name in cat_names:
    cat, _ = Categorie.objects.get_or_create(name=name)
    cats[name] = cat

# Assign existing products to categories
Produit.objects.filter(libelle='Table').update(categorie=cats['Meuble'])
Produit.objects.filter(libelle='Couette').update(categorie=cats['Linge'])
Produit.objects.filter(libelle='Chaise').update(categorie=cats['Meuble'])
Produit.objects.filter(libelle='Couverture').update(categorie=cats['Linge'])
Produit.objects.filter(libelle='Tomate').update(categorie=cats['Alimentaire'])
Produit.objects.filter(libelle='Confiture').update(categorie=cats['Alimentaire'])
Produit.objects.filter(libelle='Orange').update(categorie=cats['Frais'])

# Create Fournisseurs
f1, _ = Fournisseur.objects.get_or_create(nom='Sicam', adresse='Tunis', email='sican@topnet.tn', telephone='71254321')
f2, _ = Fournisseur.objects.get_or_create(nom='SOFAB', adresse='Sousse', email='sofab@atti.tn', telephone='73520200')
f3, _ = Fournisseur.objects.get_or_create(nom='SAID', adresse='Monastir', email='SocSaid@dist.tn', telephone='73200100')
f4, _ = Fournisseur.objects.get_or_create(nom='Farah', adresse='Sfax', email='farahdisstribution@des.tn', telephone='74800500')

# Assign existing products to Fournisseurs
Produit.objects.filter(libelle__in=['Tomate', 'Confiture']).update(fournisseur=f1)
Produit.objects.filter(libelle__in=['Table', 'Chaise', 'Couette', 'Couverture']).update(fournisseur=f2)
Produit.objects.filter(libelle='Orange').update(fournisseur=f4)

# Create ProduitNC
ProduitNC.objects.get_or_create(libelle="Microonde", description="Four à ondes", prix=365.500, type='em', Duree_garantie="2 ans")
ProduitNC.objects.get_or_create(libelle="veilleuse", description="Lampe led", prix=28.000, type='em', Duree_garantie="3 mois")
ProduitNC.objects.get_or_create(libelle="Lave vaisselle", description="15 couverts", prix=1350.500, type='em', Duree_garantie="2 ans")

print("Done TP3 setup!")
