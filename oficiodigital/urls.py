"""
URL Configuration for OficioDigital project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.views import View

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)


class HomeView(View):
    """
    Home view that redirects authenticated users to inbox,
    and unauthenticated users to login.
    """
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('messaging:inbox')
        return redirect('accounts:login')


urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Home (redirects to inbox if authenticated, else login)
    path('', HomeView.as_view(), name='home'),
    
    # App URLs
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('messaging/', include('messaging.urls', namespace='messaging')),
    path('contacts/', include('contacts.urls', namespace='contacts')),
    path('templates/', include('templates_app.urls', namespace='templates')),
    path('billing/', include('billing.urls', namespace='billing')),
    path('reports/', include('reports.urls', namespace='reports')),
    
    # API
    path('api/', include('api.urls', namespace='api')),
    
    # API Schema & Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
