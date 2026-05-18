import os
import django
import sys
import random
import urllib.request
from decimal import Decimal

# Set up Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from magasin.models import Produit, Categorie, Fournisseur

def download_image(url, filename):
    import ssl
    context = ssl._create_unverified_context()
    save_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'media', filename)
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    try:
        urllib.request.urlretrieve(url, save_path, context=context)
        return filename
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return ''

def seed_db():
    # Make sure we have a category and supplier
    cat, _ = Categorie.objects.get_or_create(name='Electroménager')
    cat_meuble, _ = Categorie.objects.get_or_create(name='Meuble')
    fourn, _ = Fournisseur.objects.get_or_create(nom='Fournisseur Premium', email='contact@premium.com', telephone='12345678')

    products_data = [
        {
            'libelle': 'Machine à Café Espresso Automatique',
            'desc': 'Savourez un café de qualité professionnelle à la maison. Cette machine élégante prépare vos boissons préférées avec une pression parfaite.',
            'prix': 1499.500,
            'cat': cat,
            'type': 'premium',
            'stock': 15,
            'img_url': 'https://images.unsplash.com/photo-1517246286411-8bb31bf323c2?q=80&w=800&auto=format&fit=crop',
            'filename': 'machine_cafe.jpg'
        },
        {
            'libelle': 'Réfrigérateur Américain Inox',
            'desc': 'Design moderne et espace optimisé. Ce réfrigérateur double porte conserve vos aliments frais plus longtemps avec sa technologie no-frost.',
            'prix': 3290.000,
            'cat': cat,
            'type': 'premium',
            'stock': 8,
            'img_url': 'https://images.unsplash.com/photo-1584622650111-993a426fbf0a?q=80&w=800&auto=format&fit=crop',
            'filename': 'refrigerateur.jpg'
        },
        {
            'libelle': 'Canapé D\'angle Scandinave',
            'desc': 'Apportez une touche nordique à votre salon avec ce canapé confortable aux lignes épurées et au tissu de haute qualité.',
            'prix': 1850.000,
            'cat': cat_meuble,
            'type': 'premium',
            'stock': 4,
            'img_url': 'https://images.unsplash.com/photo-1555041469-a586c61ea9bc?q=80&w=800&auto=format&fit=crop',
            'filename': 'canape.jpg'
        },
        {
            'libelle': 'Fauteuil en Velours Bleu',
            'desc': 'L\'élégance incarnée. Ce fauteuil en velours ultra-doux offre un confort exceptionnel et un style vintage très tendance.',
            'prix': 450.000,
            'cat': cat_meuble,
            'type': 'standard',
            'stock': 12,
            'img_url': 'https://images.unsplash.com/photo-1598300042247-d088f8ab3a91?q=80&w=800&auto=format&fit=crop',
            'filename': 'fauteuil.jpg'
        },
        {
            'libelle': 'Aspirateur Robot Intelligent',
            'desc': 'Nettoyez votre maison sans effort. Ce robot cartographie vos pièces et aspire avec précision chaque recoin.',
            'prix': 890.000,
            'cat': cat,
            'type': 'premium',
            'stock': 3,
            'img_url': 'https://images.unsplash.com/photo-1518640467707-6811f4a6ab73?q=80&w=800&auto=format&fit=crop',
            'filename': 'aspirateur.jpg'
        }
    ]

    print("Downloading images and creating products...")
    for data in products_data:
        # Download image
        img_path = download_image(data['img_url'], data['filename'])
        
        # Create product
        produit, created = Produit.objects.get_or_create(
            libelle=data['libelle'],
            defaults={
                'description': data['desc'],
                'prix': Decimal(data['prix']),
                'type': data['type'],
                'stock': random.randint(5, 50),
                'categorie': data['cat'],
                'fournisseur': fourn,
                'Img': img_path
            }
        )
        if created:
            print(f"Created: {data['libelle']}")
            # Set specific stock from data if provided
            if 'stock' in data:
                produit.stock = data['stock']
                produit.save()
        else:
            # Update existing product stock if provided in data
            if 'stock' in data:
                produit.stock = data['stock']
            if not produit.Img and img_path:
                produit.Img = img_path
            produit.save()
            print(f"Updated stock for: {data['libelle']}")
    # Seed Livreurs
    from magasin.models import Livreur
    livreurs_data = [
        {'nom': 'Ahmed Express', 'telephone': '22111333', 'vehicule': 'Moto Yamaha', 'etat': 'actif'},
        {'nom': 'Sami Livraison', 'telephone': '55444666', 'vehicule': 'Peugeot Partner', 'etat': 'actif'},
        {'nom': 'Moez Rapide', 'telephone': '99888777', 'vehicule': 'Citroen Berlingo', 'etat': 'inactif'},
    ]
    for l_data in livreurs_data:
        Livreur.objects.get_or_create(nom=l_data['nom'], defaults=l_data)
        
    print("Seeding completed successfully!")

if __name__ == '__main__':
    seed_db()
    print("Database seeding completed!")
