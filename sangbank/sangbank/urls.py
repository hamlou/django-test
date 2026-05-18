"""
BloodConnect — Main URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views

# Customize Django admin site
admin.site.site_header = '🩸 BloodConnect — Administration'
admin.site.site_title = 'BloodConnect Admin'
admin.site.index_title = 'Gestion de la plateforme'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.landing, name='landing'),
    path('accounts/', include('accounts.urls')),
    path('donations/', include('donations.urls')),
    path('campaigns/', include('campaigns.urls')),
    path('portal/', include('admin_portal.urls')),
    path('chatbot/', include('chatbot.urls')),
    path('notifications/', include('notifications.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
