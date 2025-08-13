import os
import pytest
from django.core.management import call_command
from django.test import Client
from django.urls import reverse


# Ensure Django settings are configured
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'oficiodigital.settings')
import django
django.setup()


@pytest.fixture
def client():
    """Django test client fixture."""
    return Client()


def test_django_system_checks():
    """Run Django system checks to verify configuration."""
    # This will raise an exception if there are system check errors
    call_command('check')


def test_root_url_redirects(client):
    """Test that the root URL returns a redirect."""
    response = client.get('/')
    assert response.status_code == 302, "Root URL should redirect"


def test_admin_url_requires_login(client):
    """Test that the admin URL requires login."""
    response = client.get('/admin/')
    assert response.status_code == 302, "Admin URL should redirect to login"


def test_api_health_check(client):
    """Test that the API health check endpoint is accessible."""
    response = client.get('/api/health/')
    assert response.status_code == 200, "API health check should be accessible"
    assert 'status' in response.json(), "Health check should return status"
    assert response.json()['status'] == 'healthy', "Health check should return healthy status"
