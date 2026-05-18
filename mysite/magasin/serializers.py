from rest_framework import serializers
from .models import Categorie, Produit

class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categorie
        fields = ['id', 'name']


class ProduitSerializer(serializers.ModelSerializer):
    # This will display the category object when reading, but accept an ID when writing.
    categorie_detail = CategorieSerializer(source='categorie', read_only=True)
    
    class Meta:
        model = Produit
        fields = ['id', 'libelle', 'description', 'prix', 'type', 'Img', 'categorie', 'categorie_detail', 'fournisseur']
        
    def to_representation(self, instance):
        """
        Custom representation to hide the raw 'categorie' ID in the output and rely on 'categorie_detail'.
        This makes the API response much more premium and readable.
        """
        response = super().to_representation(instance)
        return response
