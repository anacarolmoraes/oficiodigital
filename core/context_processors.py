"""
Context processors for OficioDigital.

These processors make variables available to all templates.
"""

from django.conf import settings


def branding(request):
    """
    Add branding variables to the template context.
    
    This makes the following variables available in templates:
    - brand_name: The name of the brand (e.g., 'OficioDigital')
    - brand_primary_color: The primary color for the brand (e.g., '#3B82F6')
    - brand_logo_url: The URL to the brand logo
    """
    return {
        'brand_name': settings.BRAND_NAME,
        'brand_primary_color': settings.BRAND_PRIMARY_COLOR,
        'brand_logo_url': settings.BRAND_LOGO_URL,
    }
