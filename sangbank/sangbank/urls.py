"""
BloodConnect — Main URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from . import views

# Customize Django admin site
admin.site.site_header = 'BloodConnect — Administration'
admin.site.site_title = 'BloodConnect Admin'
admin.site.index_title = 'Gestion de la plateforme'

# ── REST API Router ───────────────────────────────────────────────────────────
from accounts.api_views import DonorViewSet, HospitalViewSet
from donations.api_views import UrgentRequestViewSet, DonationViewSet, RequestResponseViewSet
from campaigns.api_views import CampaignViewSet, TimeSlotViewSet, RegistrationViewSet

router = DefaultRouter()
router.register(r'donors',            DonorViewSet,           basename='donor')
router.register(r'hospitals',         HospitalViewSet,        basename='hospital')
router.register(r'urgent-requests',   UrgentRequestViewSet,   basename='urgent-request')
router.register(r'donations',         DonationViewSet,        basename='donation')
router.register(r'request-responses', RequestResponseViewSet, basename='request-response')
router.register(r'campaigns',         CampaignViewSet,        basename='campaign')
router.register(r'time-slots',        TimeSlotViewSet,        basename='time-slot')
router.register(r'registrations',     RegistrationViewSet,    basename='registration')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.landing, name='landing'),
    path('accounts/', include('accounts.urls')),
    path('donations/', include('donations.urls')),
    path('campaigns/', include('campaigns.urls')),
    path('portal/', include('admin_portal.urls')),
    path('chatbot/', include('chatbot.urls')),
    path('notifications/', include('notifications.urls')),
    # REST API
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
