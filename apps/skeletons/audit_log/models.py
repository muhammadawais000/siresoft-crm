from django.conf import settings
from django.db import models


class AuditLogEntry(models.Model):
    """Immutable — created only by the signal handler in signals.py, never
    edited or deleted from the UI/API."""

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, related_name="+", null=True, blank=True
    )
    event_name = models.CharField(max_length=64, db_index=True)
    summary = models.CharField(max_length=500, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Audit log entries"

    def __str__(self):
        return f"{self.event_name} @ {self.created_at}"
