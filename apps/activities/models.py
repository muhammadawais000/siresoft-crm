from django.conf import settings
from django.db import models

from apps.accounts_contacts.models import Account, Contact
from apps.core.models import TimeStampedModel
from apps.deals.models import Deal
from apps.leads.models import Lead


class AttachableMixin(models.Model):
    """Explicit nullable FKs to each attachable object type, rather than a
    GenericForeignKey — keeps referential integrity, indexable filtering,
    and simple DRF serialization for a fixed, small set of target models
    (4). Exactly-one-must-be-set is validated in services.py, not the DB."""

    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, null=True, blank=True, related_name="%(class)ss")
    contact = models.ForeignKey(
        Contact, on_delete=models.CASCADE, null=True, blank=True, related_name="%(class)ss"
    )
    account = models.ForeignKey(
        Account, on_delete=models.CASCADE, null=True, blank=True, related_name="%(class)ss"
    )
    deal = models.ForeignKey(Deal, on_delete=models.CASCADE, null=True, blank=True, related_name="%(class)ss")

    class Meta:
        abstract = True


class TaskStatus(models.TextChoices):
    OPEN = "open", "Open"
    COMPLETED = "completed", "Completed"
    OVERDUE = "overdue", "Overdue"


class TaskPriority(models.TextChoices):
    LOW = "low", "Low"
    MEDIUM = "medium", "Medium"
    HIGH = "high", "High"


class Task(AttachableMixin, TimeStampedModel):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=16, choices=TaskStatus.choices, default=TaskStatus.OPEN)
    priority = models.CharField(max_length=8, choices=TaskPriority.choices, default=TaskPriority.MEDIUM)
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="tasks")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="owned_tasks")

    class Meta:
        ordering = ["due_date", "-created_at"]
        permissions = [("view_all_task", "Can view all task records regardless of owner")]

    def __str__(self):
        return self.title


class Note(AttachableMixin, TimeStampedModel):
    body = models.TextField()
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="notes")

    class Meta:
        ordering = ["-created_at"]
        permissions = [("view_all_note", "Can view all note records regardless of owner")]

    def __str__(self):
        return self.body[:50]


class ActivityType(models.TextChoices):
    CALL = "call", "Call"
    MEETING = "meeting", "Meeting"
    EMAIL = "email", "Email"


class Activity(AttachableMixin, TimeStampedModel):
    """A logged call/meeting/email. The Phase 2 Communication Hub module
    will create these automatically from synced email/calls instead of
    requiring manual entry."""

    type = models.CharField(max_length=16, choices=ActivityType.choices)
    subject = models.CharField(max_length=255)
    body = models.TextField(blank=True)
    occurred_at = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(null=True, blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="owned_activities")

    class Meta:
        ordering = ["-occurred_at"]
        permissions = [("view_all_activity", "Can view all activity records regardless of owner")]

    def __str__(self):
        return self.subject
