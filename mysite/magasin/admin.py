from django.contrib import admin
from .models import Produit, Categorie, Fournisseur, ProduitNC, Commande, CommandeLigne

admin.site.register(Produit)
admin.site.register(Categorie)
admin.site.register(Fournisseur)
admin.site.register(ProduitNC)

class CommandeLigneInline(admin.TabularInline):
    model = CommandeLigne
    extra = 1

class CommandeAdmin(admin.ModelAdmin):
    inlines = [CommandeLigneInline]
    list_display = ('id', 'dateCde', 'client', 'totalCde', 'etat')
    readonly_fields = ('totalCde',)

admin.site.register(Commande, CommandeAdmin)
