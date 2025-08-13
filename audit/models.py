from django.conf import settings
from django.db import models

from tenants.models import TenantAwareModel


class AuditLog(TenantAwareModel):
    """
    Model for storing audit logs of all actions performed in the system.
    Each log entry records who performed an action, what action was performed,
    on which object, and what changes were made.
    """

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
        help_text="User who performed the action (null if system action)",
    )
    action = models.CharField(
        max_length=64,
        db_index=True,
        help_text="Action type (create/update/delete/login)",
    )
    object_type = models.CharField(
        max_length=255,
        help_text="Affected model",
    )
    object_id = models.CharField(
        max_length=255,
        help_text="Affected object PK",
    )
    changes = models.JSONField(
        null=True,
        blank=True,
        help_text="JSON with field changes",
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="Client IP address",
    )
    user_agent = models.TextField(
        blank=True,
        help_text="Client user-agent",
    )

    class Meta:
        indexes = [
            models.Index(fields=["action"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["object_type", "object_id"]),
        ]
        ordering = ["-created_at"]
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"

    def __str__(self):
        actor = self.actor or "System"
        prefix = f"{self.action}:{self.object_type}#{self.object_id}"
        return f"{prefix} ({actor})"
