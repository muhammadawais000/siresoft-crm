from django.conf import settings
from django.db import models

from apps.core.events import KNOWN_EVENTS


class WebhookEndpoint(models.Model):
    name = models.CharField(max_length=255)
    target_url = models.URLField()
    event_name = models.CharField(max_length=64, choices=KNOWN_EVENTS)
    is_active = models.BooleanField(default=True)
    secret = models.CharField(max_length=255, blank=True, help_text="Sent as the X-Webhook-Secret header.")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class WebhookDeliveryLog(models.Model):
    endpoint = models.ForeignKey(WebhookEndpoint, on_delete=models.CASCADE, related_name="deliveries")
    event_name = models.CharField(max_length=64)
    payload = models.JSONField(default=dict, blank=True)
    response_status = models.IntegerField(null=True, blank=True)
    success = models.BooleanField(default=False)
    error = models.CharField(max_length=500, blank=True)
    delivered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-delivered_at"]

    def __str__(self):
        return f"{self.endpoint.name} @ {self.delivered_at}"
