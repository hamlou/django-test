import os
import django
import shutil
import uuid

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from magasin.models import Produit

def update_product_images():
    source_folder = r"C:\Users\hp\Desktop\DDjango\44"
    media_folder = r"C:\Users\hp\Desktop\DDjango\mysite\media"
    
    if not os.path.exists(media_folder):
        os.makedirs(media_folder)
        
    # Get all images from folder 44
    image_files = [f for f in os.listdir(source_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp'))]
    
    if not image_files:
        print("No images found in folder 44.")
        return
        
    products = Produit.objects.all()
    num_images = len(image_files)
    
    print(f"Found {num_images} images and {products.count()} products.")
    
    for i, product in enumerate(products):
        # Select image (cycling through the list)
        source_image_name = image_files[i % num_images]
        source_path = os.path.join(source_folder, source_image_name)
        
        # Create a unique destination name
        ext = os.path.splitext(source_image_name)[1]
        dest_filename = f"product_{product.id}_{uuid.uuid4().hex[:8]}{ext}"
        dest_path = os.path.join(media_folder, dest_filename)
        
        try:
            shutil.copy2(source_path, dest_path)
            # Update product in DB
            product.Img = dest_filename
            product.save()
            print(f"Updated Product {product.id} ({product.libelle}) with {source_image_name}")
        except Exception as e:
            print(f"Failed to update Product {product.id}: {e}")

if __name__ == "__main__":
    update_product_images()
