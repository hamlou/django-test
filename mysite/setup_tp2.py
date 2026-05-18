import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from magasin.models import Produit
from django.contrib.auth.models import User, Group, Permission
from django.contrib.contenttypes.models import ContentType

# Clear existing to avoid duplicates if run multiple times
Produit.objects.all().delete()

# Exercice 1.3
Produit.objects.create(libelle="Table", description="Table ronde diamètre 85 cm", prix=65.500, type='em')
Produit.objects.create(libelle="Couette", description="220x200 double face", prix=98.000, type='em')
Produit.objects.create(libelle="Tomate", description="Boite 800gr", prix=3.500, type='cs')
Produit.objects.create(libelle="Pomme", description="Pomme rouge sbiba", prix=4.500, type='fr')

# Exercice 1.4
print("Produits > 50 DT:")
print(Produit.objects.filter(prix__gt=50.000))

# Exercice 1.5
try:
    p = Produit.objects.get(libelle='Table') 
    p.prix = 69.500
    p.save()
except Exception as e:
    print(e)

# Exercice 1.6
try:
    p = Produit.objects.get(libelle='Pomme')
    p.delete()
except Exception as e:
    print(e)

# Exercice 2.1
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin')

# Exercice 2.5
group, created = Group.objects.get_or_create(name='goupeDSI')
content_type = ContentType.objects.get_for_model(Produit)
permissions = Permission.objects.filter(content_type=content_type, codename__in=['add_produit', 'change_produit', 'view_produit', 'delete_produit'])
group.permissions.set(permissions)

# Exercice 2.6
if not User.objects.filter(username='etudiant').exists():
    user = User.objects.create_user('etudiant', 'etudiant@example.com', 'etudiant')
    user.groups.add(group)
    user.is_staff = True # required to access admin interface
    user.save()

# Exercice 2.8
Produit.objects.create(libelle="Chaise", description="Chaise roulante", prix=120.500, type='em')
Produit.objects.create(libelle="Couverture", description="220x240 double face", prix=120.000, type='em')
Produit.objects.create(libelle="Confiture", description="Boite 400gr", prix=2.500, type='cs')
Produit.objects.create(libelle="Orange", description="Orange tompson", prix=2.500, type='fr')

print("Done!")
