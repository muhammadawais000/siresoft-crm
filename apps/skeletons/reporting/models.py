from django.db import models

from apps.core.models import OwnedModel


class ReportType(models.TextChoices):
    LEAD_FUNNEL = "lead_funnel", "Lead Funnel"
    PIPELINE_FORECAST = "pipeline_forecast", "Pipeline Forecast"
    DEAL_VELOCITY = "deal_velocity", "Deal Velocity"


class SavedReport(OwnedModel):
    name = models.CharField(max_length=255)
    report_type = models.CharField(max_length=32, choices=ReportType.choices)

    class Meta(OwnedModel.Meta):
        ordering = ["-created_at"]
        permissions = [("view_all_savedreport", "Can view all savedreport records regardless of owner")]

    def __str__(self):
        return self.name
