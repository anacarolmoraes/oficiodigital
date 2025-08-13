"""
Middleware for tenant handling in OficioDigital.

This module provides middleware to extract tenant information from the request
and make it available throughout the request lifecycle.
"""

import os
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin

from tenants.models import Tenant


def get_subdomain(host):
    """
    Extract the subdomain from the host.
    
    Args:
        host (str): The host from request.get_host(), e.g. 'tenant.oficiodigital.com.br' or 'localhost:8000'
        
    Returns:
        str or None: The subdomain if found, otherwise None
    
    Examples:
        >>> get_subdomain('tenant.oficiodigital.com.br')
        'tenant'
        >>> get_subdomain('localhost:8000')
        None
        >>> get_subdomain('oficiodigital.com.br')
        None
        >>> get_subdomain('www.oficiodigital.com.br')
        'www'
    """
    # Get base domain from settings or environment, default to oficiodigital.com.br
    base_domain = getattr(settings, 'BASE_DOMAIN', 
                         os.environ.get('BASE_DOMAIN', 'oficiodigital.com.br'))
    
    # Remove port if present
    if ':' in host:
        host = host.split(':')[0]
    
    # Handle localhost and IP addresses
    if host == 'localhost' or host.replace('.', '').isdigit():
        return None
    
    # If host doesn't contain the base domain, it's likely a local development domain
    if base_domain not in host:
        return None
    
    # Extract subdomain
    subdomain = host.replace(f'.{base_domain}', '')
    
    # If subdomain equals host, then there was no subdomain
    if subdomain == host or subdomain == base_domain:
        return None
    
    return subdomain


class TenantMiddleware(MiddlewareMixin):
    """
    Middleware that extracts tenant information from the request.
    
    This middleware extracts the subdomain from the request host,
    looks up the corresponding Tenant, and attaches it to the request
    as request.tenant. If no tenant is found, request.tenant is set to None.
    """
    
    def process_request(self, request):
        """
        Process the request to extract and attach tenant information.
        
        Args:
            request: The Django request object
            
        Returns:
            None: This middleware doesn't return a response
        """
        # Get the host from the request
        host = request.get_host()
        
        # Extract the subdomain
        subdomain = get_subdomain(host)
        
        # Set default tenant to None
        request.tenant = None
        
        # If subdomain exists, try to find the corresponding tenant
        if subdomain:
            try:
                request.tenant = Tenant.objects.get(subdomain=subdomain, is_active=True)
            except Tenant.DoesNotExist:
                # No tenant found for this subdomain, leave request.tenant as None
                pass
        
        # Store the subdomain on the request for later use
        request.subdomain = subdomain
        
        # Continue processing the request
        return None
