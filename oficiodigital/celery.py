"""
Celery configuration for OficioDigital.

This module configures the Celery app for asynchronous task processing.
"""

import os

from celery import Celery

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'oficiodigital.settings')

# Create the Celery app
app = Celery('oficiodigital')

# Read configuration from Django settings, namespace='CELERY' means all celery-related
# configuration keys should have a `CELERY_` prefix in Django settings.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Configure broker and backend from environment variables
app.conf.update(
    broker_url=os.environ.get('CELERY_BROKER_URL', 'redis://redis:6379/1'),
    result_backend=os.environ.get('CELERY_RESULT_BACKEND', 'redis://redis:6379/2'),
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='America/Sao_Paulo',  # Brazil timezone
    enable_utc=True,
)


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """Task for debugging purposes."""
    print(f'Request: {self.request!r}')
