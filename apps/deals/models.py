from django.conf import settings
from django.db import models

from apps.accounts_contacts.models import Account, Contact
from apps.core.models import OwnedModel, TimeStampedModel


class Pipeline(models.Model):
    """A tenant can run multiple pipelines (e.g. New Business vs Renewal)."""

    name = models.CharField(max_length=128)
    is_default = models.BooleanField(default=False)

    class Meta:
        permissions = [("view_all_pipeline", "Can view all pipeline records regardless of owner")]

    def __str__(self):
        return self.name


class PipelineStage(models.Model):
    pipeline = models.ForeignKey(Pipeline, on_delete=models.CASCADE, related_name="stages")
    name = models.CharField(max_length=128)
    order = models.PositiveIntegerField(default=0)
    probability = models.DecimalField(
        max_digits=5, decimal_places=2, default=0, help_text="0-100, used for forecasting."
    )
    is_won = models.BooleanField(default=False)
    is_lost = models.BooleanField(default=False)

    class Meta:
        ordering = ["pipeline", "order"]
        permissions = [
            ("view_all_pipelinestage", "Can view all pipelinestage records regardless of owner")
        ]

    def __str__(self):
        return f"{self.pipeline.name} / {self.name}"


class DealStatus(models.TextChoices):
    OPEN = "open", "Open"
    WON = "won", "Won"
    LOST = "lost", "Lost"


class Deal(OwnedModel):
    name = models.CharField(max_length=255)
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="deals")
    primary_contact = models.ForeignKey(
        Contact, on_delete=models.SET_NULL, related_name="deals", null=True, blank=True
    )
    pipeline = models.ForeignKey(Pipeline, on_delete=models.PROTECT, related_name="deals")
    stage = models.ForeignKey(PipelineStage, on_delete=models.PROTECT, related_name="deals")
    amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    currency = models.CharField(max_length=8, default="USD")
    expected_close_date = models.DateField(null=True, blank=True)
    actual_close_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=8, choices=DealStatus.choices, default=DealStatus.OPEN)
    lost_reason = models.CharField(max_length=255, blank=True)

    class Meta(OwnedModel.Meta):
        ordering = ["-created_at"]
        permissions = [("view_all_deal", "Can view all deal records regardless of owner")]

    def __str__(self):
        return self.name


class DealStageHistory(TimeStampedModel):
    """Append-only. Written exclusively by deals.services.move_deal_stage() —
    never edited directly. Feeds future forecasting/velocity reporting."""

    deal = models.ForeignKey(Deal, on_delete=models.CASCADE, related_name="stage_history")
    from_stage = models.ForeignKey(
        PipelineStage, on_delete=models.PROTECT, related_name="+", null=True, blank=True
    )
    to_stage = models.ForeignKey(PipelineStage, on_delete=models.PROTECT, related_name="+")
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Deal stage history"

    def __str__(self):
        return f"{self.deal.name}: {self.from_stage} -> {self.to_stage}"
