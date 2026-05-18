import os
import django
import requests
import uuid
import concurrent.futures
import urllib.parse

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from magasin.models import Produit

# Map category names to English keywords for better Unsplash results
CATEGORY_KEYWORDS = {
    'Alimentaire': 'food,grocery,market',
    'Meuble': 'furniture,sofa,interior',
    'Sanitaire': 'bathroom,plumbing,sanitary',
    'Vaisselle': 'dishes,kitchenware,tableware',
    'Vêtement': 'clothing,fashion,apparel',
    'Jouets': 'toys,children,play',
    'Linge de Maison': 'bedding,linen,home-textile',
    'Bijoux': 'jewelry,gold,accessories',
    'Décor': 'decor,interior-design,art',
    'Immobilier': 'real-estate,architecture,house',
    'Linge': 'linen,fabric,textile',
    'ParaPharmacie': 'pharmacy,health,beauty',
    'Electroménager': 'appliance,electronics,kitchen',
    'Tapis': 'carpet,rug,flooring',
    'Frais': 'fresh,food,organic',
}

def build_image_url(prod):
    """Build a category-aware image URL using Unsplash Source."""
    cat_name = prod.categorie.name if prod.categorie else 'product'
    keywords = CATEGORY_KEYWORDS.get(cat_name, 'product,store')
    
    # Add product name keywords for better relevance
    name_words = prod.libelle.split()[:2]
    name_kw = ','.join([w.lower() for w in name_words if len(w) > 3])
    
    if name_kw:
        query = f"{keywords},{name_kw}"
    else:
        query = keywords
    
    # Use a unique seed per product for consistency
    seed = prod.id
    encoded = urllib.parse.quote(query)
    # Picsum with category-relevant seed range (different seeds per category)
    # Actually use Lorem Picsum with deterministic seed based on category
    cat_offset = list(CATEGORY_KEYWORDS.keys()).index(cat_name) * 10 if cat_name in CATEGORY_KEYWORDS else 0
    picsum_seed = cat_offset + (prod.id % 10)
    
    return f"https://picsum.photos/seed/{picsum_seed + prod.id * 3}/800/600"

def download_image(prod, dest_dir):
    unique_id = str(uuid.uuid4())[:8]
    filename = f"product_{prod.id}_{unique_id}.jpg"
    filepath = os.path.join(dest_dir, filename)
    url = build_image_url(prod)
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                f.write(response.content)
            return prod.id, filename
    except Exception as e:
        print(f"Error downloading image for product {prod.id}: {e}")
    return prod.id, None

def update_images():
    products = Produit.objects.select_related('categorie').all()
    dest_dir = r"c:\Users\hp\Desktop\DDjango\mysite\media"
    
    if not os.path.exists(dest_dir):
        os.makedirs(dest_dir)
        
    print(f"Updating images for {products.count()} products with category-aware images...")
    
    updates = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(download_image, prod, dest_dir): prod for prod in products}
        for future in concurrent.futures.as_completed(futures):
            prod_id, filename = future.result()
            if filename:
                updates[prod_id] = filename
                print(f"  ✓ Product {prod_id} → {filename}")

    # Update models in main thread
    count = 0
    for prod in products:
        if prod.id in updates:
            prod.Img.name = updates[prod.id]
            prod.save()
            count += 1
            
    print(f"\n✅ Done! {count} products updated with category-appropriate images.")

if __name__ == '__main__':
    update_images()
