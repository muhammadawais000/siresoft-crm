from django.conf import settings
from django.db import models

from apps.core.events import KNOWN_EVENTS


class WorkflowActionType(models.TextChoices):
    NOTIFY_OWNER = "notify_owner", "Notify the record owner"
    CREATE_FOLLOWUP_TASK = "create_followup_task", "Create a follow-up task"


class WorkflowRule(models.Model):
    """Tenant-configurable trigger -> action rule. Replaces the hardcoded
    `@events.on(...)` handlers other apps register in their signals.py —
    but reuses the exact same `apps.core.events.dispatch()` call sites, so
    no rework was needed in leads/deals/ticketing when this shipped."""

    name = models.CharField(max_length=255)
    trigger_event = models.CharField(max_length=64, choices=KNOWN_EVENTS)
    is_active = models.BooleanField(default=True)
    action_type = models.CharField(max_length=32, choices=WorkflowActionType.choices)
    action_config = models.JSONField(default=dict, blank=True, help_text="e.g. {\"title\": \"Follow up\", \"due_in_days\": 2}")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class WorkflowRunLog(models.Model):
    rule = models.ForeignKey(WorkflowRule, on_delete=models.CASCADE, related_name="run_logs")
    event_name = models.CharField(max_length=64)
    success = models.BooleanField(default=True)
    detail = models.CharField(max_length=500, blank=True)
    triggered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-triggered_at"]

    def __str__(self):
        return f"{self.rule.name} @ {self.triggered_at}"
