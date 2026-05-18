"""
fix_images.py — Download accurate product images using loremflickr.com
loremflickr searches real Flickr photos by keyword, giving relevant results.
Run: python fix_images.py
"""
import os, sys, time, uuid, requests, concurrent.futures

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
import django; django.setup()

from magasin.models import Produit

# Precise English keywords per category → these become Flickr tag searches
CATEGORY_KW = {
    'Alimentaire':      'food grocery',
    'Meuble':           'furniture interior',
    'Sanitaire':        'bathroom plumbing',
    'Vaisselle':        'dishes tableware',
    'Vêtement':         'clothing fashion',
    'Jouets':           'toys children',
    'Linge de Maison':  'bedding linens',
    'Bijoux':           'jewelry gold',
    'Décor':            'home decor',
    'Immobilier':       'architecture house',
    'Linge':            'textile fabric',
    'ParaPharmacie':    'pharmacy health beauty',
    'Electroménager':   'appliance electronics',
    'Tapis':            'carpet rug',
    'Frais':            'fresh food organic',
}

MEDIA_DIR = r"c:\Users\hp\Desktop\DDjango\mysite\media"
os.makedirs(MEDIA_DIR, exist_ok=True)

def build_keywords(prod):
    """Build a comma-joined keyword string from product name + category."""
    cat = prod.categorie.name if prod.categorie else ''
    cat_kw = CATEGORY_KW.get(cat, cat.lower())

    # Extract meaningful words from the product name (skip short words)
    name_words = [w.lower() for w in prod.libelle.split() if len(w) > 3]
    name_kw = ' '.join(name_words[:3])

    # Combine: name words first (most specific), then category fallback
    combined = f"{name_kw} {cat_kw}".strip()
    return combined.replace(' ', ',')

def download_image(prod):
    """Download a keyword-accurate image for a product."""
    keywords = build_keywords(prod)
    # loremflickr.com/WxH/keyword1,keyword2 - uses seed for consistency
    url = f"https://loremflickr.com/800/600/{keywords}?random={prod.id}"

    unique_id = str(uuid.uuid4())[:8]
    filename = f"product_{prod.id}_{unique_id}.jpg"
    filepath = os.path.join(MEDIA_DIR, filename)

    try:
        r = requests.get(url, timeout=15, allow_redirects=True)
        if r.status_code == 200 and len(r.content) > 5000:
            with open(filepath, 'wb') as f:
                f.write(r.content)
            return prod.id, filename, keywords
        else:
            # Fallback: use category keywords only
            fallback_url = f"https://loremflickr.com/800/600/{CATEGORY_KW.get(prod.categorie.name if prod.categorie else 'product', 'product').replace(' ', ',')}?random={prod.id * 7}"
            r2 = requests.get(fallback_url, timeout=15, allow_redirects=True)
            if r2.status_code == 200 and len(r2.content) > 5000:
                with open(filepath, 'wb') as f:
                    f.write(r2.content)
                return prod.id, filename, f"[fallback] {keywords}"
    except Exception as e:
        print(f"  ✗ Product {prod.id} ({prod.libelle}): {e}")
    return prod.id, None, keywords


def run():
    products = list(Produit.objects.select_related('categorie').all())
    print(f"[IMG] Updating images for {len(products)} products with keyword-accurate photos...\n")

    updates = {}
    # Process in batches to avoid overwhelming loremflickr
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(download_image, p): p for p in products}
        for future in concurrent.futures.as_completed(futures):
            prod_id, filename, kw = future.result()
            if filename:
                updates[prod_id] = filename
                prod = futures[future]
                print(f"  OK [{prod_id:3d}] {prod.libelle[:35]:<35} -> {kw}")
            else:
                prod = futures[future]
                print(f"  ERR [{prod_id:3d}] {prod.libelle[:35]:<35} FAILED")
            time.sleep(0.05)  # small courtesy delay

    print(f"\n[DB] Saving {len(updates)} image paths to database...")
    count = 0
    for prod in products:
        if prod.id in updates:
            prod.Img.name = updates[prod.id]
            prod.save(update_fields=['Img'])
            count += 1

    print(f"\n[DONE] {count}/{len(products)} products updated with matching images.")

if __name__ == '__main__':
    run()
