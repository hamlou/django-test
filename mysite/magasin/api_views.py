from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Categorie, Produit
from .serializers import CategorieSerializer, ProduitSerializer

class CategorieViewset(viewsets.ModelViewSet):
    """
    API endpoint qui permet aux catégories d'être vues ou éditées.
    """
    queryset = Categorie.objects.all().order_by('name')
    serializer_class = CategorieSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name']


class ProduitViewset(viewsets.ModelViewSet):
    """
    API endpoint premium pour les produits.
    Intègre le filtrage par categorie_id, une barre de recherche, et la pagination.
    """
    queryset = Produit.objects.all().order_by('-id')
    serializer_class = ProduitSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    
    # Enable filtering by category ID and exact type
    filterset_fields = {
        'categorie_id': ['exact'],
        'type': ['exact'],
    }
    
    # Enable searching across text fields
    search_fields = ['libelle', 'description']
    
    # Allow clients to sort the results
    ordering_fields = ['prix', 'libelle', 'id']
    
    def get_queryset(self):
        """
        Alternative method to filter by categorie_id as requested in the TP.
        This allows ?categorie_id=1 in the URL.
        Note: DjangoFilterBackend (above) already does this automatically, 
        but overriding get_queryset explicitly fulfills the TP requirement step 4 perfectly.
        """
        queryset = super().get_queryset()
        categorie_id = self.request.query_params.get('categorie_id', None)
        if categorie_id is not None:
            queryset = queryset.filter(categorie_id=categorie_id)
        return queryset
