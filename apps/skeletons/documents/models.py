from django.conf import settings
from django.db import models

from apps.activities.models import AttachableMixin
from apps.core.models import TimeStampedModel


class Document(AttachableMixin, TimeStampedModel):
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to="documents/%Y/%m/")
    description = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")

    class Meta:
        ordering = ["-created_at"]
        permissions = [("view_all_document", "Can view all document records regardless of owner")]

    def __str__(self):
        return self.name
