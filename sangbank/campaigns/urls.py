from django.urls import path
from . import views

urlpatterns = [
    path('', views.campaign_list, name='campaign_list'),
    path('<int:campaign_id>/', views.campaign_detail, name='campaign_detail'),
    path('create/', views.create_campaign, name='create_campaign'),
    path('<int:campaign_id>/manage/', views.manage_campaign, name='manage_campaign'),
    path('slot/<int:slot_id>/register/', views.register_for_slot, name='register_for_slot'),
    path('registration/<int:registration_id>/cancel/', views.cancel_registration, name='cancel_registration'),
]
