from django.db import models

from apps.accounts_contacts.models import Account, Contact
from apps.core.models import OwnedModel
from apps.deals.models import Deal


class LeadSource(models.TextChoices):
    WEB = "web", "Web"
    REFERRAL = "referral", "Referral"
    EVENT = "event", "Event"
    COLD_CALL = "cold_call", "Cold Call"
    IMPORT = "import", "Import"
    OTHER = "other", "Other"


class LeadStatus(models.TextChoices):
    NEW = "new", "New"
    CONTACTED = "contacted", "Contacted"
    QUALIFIED = "qualified", "Qualified"
    UNQUALIFIED = "unqualified", "Unqualified"
    CONVERTED = "converted", "Converted"


class Lead(OwnedModel):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, db_index=True)
    phone = models.CharField(max_length=32, blank=True)
    company_name = models.CharField(max_length=255, blank=True)
    job_title = models.CharField(max_length=128, blank=True)
    source = models.CharField(max_length=16, choices=LeadSource.choices, default=LeadSource.OTHER)
    status = models.CharField(max_length=16, choices=LeadStatus.choices, default=LeadStatus.NEW)
    score = models.IntegerField(default=0)
    assigned_at = models.DateTimeField(null=True, blank=True)
    converted_at = models.DateTimeField(null=True, blank=True)
    converted_account = models.ForeignKey(
        Account, on_delete=models.SET_NULL, null=True, blank=True, related_name="converted_from_leads"
    )
    converted_contact = models.ForeignKey(
        Contact, on_delete=models.SET_NULL, null=True, blank=True, related_name="converted_from_leads"
    )
    converted_deal = models.ForeignKey(
        Deal, on_delete=models.SET_NULL, null=True, blank=True, related_name="converted_from_leads"
    )
    notes_summary = models.TextField(blank=True)

    class Meta(OwnedModel.Meta):
        ordering = ["-created_at"]
        permissions = [("view_all_lead", "Can view all lead records regardless of owner")]

    def __str__(self):
        return f"{self.first_name} {self.last_name}".strip() or self.email

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()
