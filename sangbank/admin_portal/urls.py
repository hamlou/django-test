from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('hospital/<int:hospital_id>/validate/', views.validate_hospital, name='validate_hospital'),
    path('export/donors/', views.export_donors_csv, name='export_donors_csv'),
    path('export/requests/', views.export_requests_csv, name='export_requests_csv'),
    path('export/campaign-participants/', views.export_campaign_participants_csv, name='export_campaign_participants_csv'),
    path('export/rapport-pdf/', views.export_pdf_report, name='export_pdf_report'),
    path('donors/', views.admin_donors_list, name='admin_donors_list'),
    path('hospitals/', views.admin_hospitals_list, name='admin_hospitals_list'),
]
