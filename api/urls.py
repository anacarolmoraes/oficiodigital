from django.http import JsonResponse
from django.urls import include, path
from django.utils import timezone
from rest_framework import permissions, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.routers import DefaultRouter


# Placeholder viewsets
class MessageViewSet(viewsets.ViewSet):
    """
    Placeholder viewset for messages.

    This will be replaced with a proper ModelViewSet in the future.
    """

    permission_classes = [permissions.IsAuthenticated]


class ContactViewSet(viewsets.ViewSet):
    """
    Placeholder viewset for contacts.

    This will be replaced with a proper ModelViewSet in the future.
    """

    permission_classes = [permissions.IsAuthenticated]


# Create a router and register our viewsets with it
router = DefaultRouter()
router.register(r"messages", MessageViewSet, basename="message")
router.register(r"contacts", ContactViewSet, basename="contact")


@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    """
    Simple health check endpoint.

    Returns:
        JSON response with status, timestamp, and version information.
    """
    return JsonResponse(
        {
            "status": "healthy",
            "timestamp": timezone.now().isoformat(),
            "version": "0.1.0",
            "service": "OficioDigital API",
        }
    )


app_name = "api"

urlpatterns = [
    # API root provided by DefaultRouter
    path("", include(router.urls)),
    # Health check endpoint
    path("health/", health_check, name="health"),
    # Authentication endpoints
    path("auth/", include("rest_framework.urls", namespace="rest_framework")),
]
