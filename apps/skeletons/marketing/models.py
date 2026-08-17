from django.db import models

from apps.core.models import OwnedModel, TimeStampedModel
from apps.leads.models import Lead


class CampaignType(models.TextChoices):
    EMAIL = "email", "Email"
    SOCIAL = "social", "Social"
    EVENT = "event", "Event"
    OTHER = "other", "Other"


class CampaignStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    ACTIVE = "active", "Active"
    COMPLETED = "completed", "Completed"


class Campaign(OwnedModel):
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=16, choices=CampaignType.choices, default=CampaignType.EMAIL)
    status = models.CharField(max_length=16, choices=CampaignStatus.choices, default=CampaignStatus.DRAFT)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    budget = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    description = models.TextField(blank=True)

    class Meta(OwnedModel.Meta):
        ordering = ["-created_at"]
        permissions = [("view_all_campaign", "Can view all campaign records regardless of owner")]

    def __str__(self):
        return self.name


class CampaignMemberStatus(models.TextChoices):
    SENT = "sent", "Sent"
    OPENED = "opened", "Opened"
    CLICKED = "clicked", "Clicked"
    CONVERTED = "converted", "Converted"


class CampaignMember(TimeStampedModel):
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name="members")
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="campaign_memberships")
    status = models.CharField(
        max_length=16, choices=CampaignMemberStatus.choices, default=CampaignMemberStatus.SENT
    )

    class Meta:
        ordering = ["-created_at"]
        unique_together = [("campaign", "lead")]

    def __str__(self):
        return f"{self.lead} in {self.campaign}"
