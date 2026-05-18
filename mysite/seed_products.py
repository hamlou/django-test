import os
import django
import random
import shutil

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from magasin.models import Produit, Categorie, Fournisseur

def seed():
    # Setup media directory
    src_dir = r"c:\Users\hp\Desktop\DDjango\44"
    dest_dir = r"c:\Users\hp\Desktop\DDjango\mysite\media"
    
    if not os.path.exists(dest_dir):
        os.makedirs(dest_dir)
        
    image_files = []
    if os.path.exists(src_dir):
        for f in os.listdir(src_dir):
            if f.endswith(('.png', '.jpg', '.jpeg')):
                src_path = os.path.join(src_dir, f)
                # Clean filename for django
                clean_name = f.replace(" ", "_").replace(",", "")
                dest_path = os.path.join(dest_dir, clean_name)
                shutil.copy2(src_path, dest_path)
                image_files.append(clean_name)
    
    if not image_files:
        print("No images found to seed.")
        return

    # Categories we want to ensure exist
    cat_names = ['Immobilier', 'Meuble', 'Electroménager', 'Vêtement', 'Bijoux', 'Décor']
    categories = []
    for name in cat_names:
        cat, _ = Categorie.objects.get_or_create(name=name)
        categories.append(cat)
        
    # Ensure at least one fournisseur exists
    fournisseur, _ = Fournisseur.objects.get_or_create(
        nom="Fournisseur Premium",
        defaults={'adresse': 'Tunis', 'email': 'contact@premium.tn', 'telephone': '71000000'}
    )

    # 1. Assign images to existing products if they don't have one
    existing_products = Produit.objects.all()
    for prod in existing_products:
        if not prod.Img:
            prod.Img.name = random.choice(image_files)
            prod.save()
            print(f"Updated existing product: {prod.libelle}")

    # 2. Create 34 new products
    print("Creating 34 new products...")
    adjectives = ["Premium", "Luxe", "Moderne", "Élégant", "Vintage", "Design", "Pro", "Confort"]
    nouns = ["Villa", "Canapé", "Réfrigérateur", "Veste", "Collier", "Vase", "Montre", "Bureau"]
    
    for i in range(34):
        cat = random.choice(categories)
        libelle = f"{random.choice(adjectives)} {random.choice(nouns)} {i+100}"
        prix = random.uniform(50.0, 5000.0)
        stock = random.randint(5, 50)
        img = random.choice(image_files)
        
        prod = Produit.objects.create(
            libelle=libelle,
            description=f"Un produit exceptionnel de la catégorie {cat.name}. Parfait pour vos besoins.",
            prix=prix,
            type='premium',
            stock=stock,
            categorie=cat,
            fournisseur=fournisseur
        )
        prod.Img.name = img
        prod.save()
        
    print("Seeding completed successfully! 34 new products added and images updated.")

if __name__ == '__main__':
    seed()
