from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/donor/', views.register_donor, name='register_donor'),
    path('register/hospital/', views.register_hospital, name='register_hospital'),
    path('home/', views.home, name='home'),

    # Donor
    path('donor/dashboard/', views.donor_dashboard, name='donor_dashboard'),
    path('donor/profile/', views.donor_profile, name='donor_profile'),
    path('donor/hospitals-map/', views.hospitals_map, name='hospitals_map'),
    path('donor/toggle-availability/', views.toggle_availability, name='toggle_availability'),
    path('donor/respond/<int:request_id>/', views.respond_to_request, name='respond_to_request'),

    # Hospital
    path('hospital/dashboard/', views.hospital_dashboard, name='hospital_dashboard'),
    path('hospital/request/new/', views.create_urgent_request, name='create_urgent_request'),
    path('hospital/request/<int:request_id>/edit/', views.edit_urgent_request, name='edit_urgent_request'),
    path('hospital/request/<int:request_id>/close/', views.close_urgent_request, name='close_urgent_request'),
    path('hospital/request/<int:request_id>/responses/', views.view_responses, name='view_responses'),
    path('hospital/request/<int:request_id>/matching/', views.matched_donors, name='matched_donors'),
    path('hospital/donation/register/', views.register_donation, name='register_donation'),
]
