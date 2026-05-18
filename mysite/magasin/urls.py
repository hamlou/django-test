from django.urls import path, include
from rest_framework import routers
from . import views
from . import api_views

# Removed API router, moved to mysite/urls.py

urlpatterns = [
    path('', views.index, name='index'),
    path('nouveau-produit/', views.nouveau_produit, name='nouveau_produit'),
    path('vitrine/', views.vitrine, name='vitrine'),
    path('nouvFournisseur/', views.nouveauFournisseur, name='nouveauFour'),
    path('commande/', views.commande, name='commande'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('support/', views.support_ticket, name='support'),
    path('ajouter-panier/<int:produit_id>/', views.ajouter_panier, name='ajouter_panier'),

    # ── Panier & Stripe Payment ──────────────────────────────
    path('panier/', views.mon_panier, name='mon_panier'),
    path('panier/supprimer/<int:ligne_id>/', views.supprimer_ligne_panier, name='supprimer_ligne_panier'),
    path('paiement/checkout/', views.create_checkout_session, name='create_checkout_session'),
    path('paiement/succes/', views.payment_success, name='payment_success'),
    path('paiement/annule/', views.payment_cancel, name='payment_cancel'),
    path('panier/soumettre/', views.soumettre_commande, name='soumettre_commande'),
    path('commande/approuver/<int:commande_id>/', views.approuver_commande, name='approuver_commande'),
    path('livreur/toggle/<int:livreur_id>/', views.toggle_livreur_status, name='toggle_livreur_status'),
    path('livreur/creer/', views.creer_livreur, name='creer_livreur'),

    # Internal API Routes
    path('api/generate-desc/', views.api_generate_description, name='generate_desc'),
    path('api/chat/', views.api_chat, name='api_chat'),
    path('api/google-login/', views.api_google_login, name='api_google_login'),
    path('api/crm-data/', views.api_crm_data, name='api_crm_data'),

    # Auth Routes
    path('verify-email/<str:token>/', views.verify_email, name='verify_email'),
]
