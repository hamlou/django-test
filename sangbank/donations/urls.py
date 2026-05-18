from django.urls import path
from . import views

urlpatterns = [
    path('urgent/', views.urgent_requests_list, name='urgent_requests_list'),
    path('history/', views.donation_history, name='donation_history'),
    path('compatibility/', views.compatibility_table, name='compatibility_table'),
    path('certificate/<int:donation_id>/', views.donation_certificate, name='donation_certificate'),
]
