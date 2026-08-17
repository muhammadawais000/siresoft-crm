from django.conf import settings
from django.db import models

from apps.activities.models import AttachableMixin
from apps.core.models import TimeStampedModel


class MessageDirection(models.TextChoices):
    INBOUND = "inbound", "Inbound"
    OUTBOUND = "outbound", "Outbound"


class MessageChannel(models.TextChoices):
    EMAIL = "email", "Email"
    SMS = "sms", "SMS"
    CHAT = "chat", "Chat"


class CommunicationLog(AttachableMixin, TimeStampedModel):
    """A unified inbox entry — logged manually in this pass (real inbound
    email/SMS sync is a later integration, not a data-model change)."""

    direction = models.CharField(max_length=8, choices=MessageDirection.choices)
    channel = models.CharField(max_length=8, choices=MessageChannel.choices, default=MessageChannel.EMAIL)
    subject = models.CharField(max_length=255, blank=True)
    body = models.TextField(blank=True)
    logged_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")

    class Meta:
        ordering = ["-created_at"]
        permissions = [
            ("view_all_communicationlog", "Can view all communicationlog records regardless of owner")
        ]

    def __str__(self):
        return self.subject or f"{self.get_channel_display()} ({self.get_direction_display()})"
