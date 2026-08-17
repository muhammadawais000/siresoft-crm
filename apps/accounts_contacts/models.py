from django.db import models

from apps.core.models import OwnedModel


class Account(OwnedModel):
    """A company/organization — the customer-facing entity Contacts and
    Deals attach to."""

    name = models.CharField(max_length=255)
    industry = models.CharField(max_length=128, blank=True)
    website = models.URLField(blank=True)
    phone = models.CharField(max_length=32, blank=True)
    billing_address = models.TextField(blank=True)
    employee_count = models.PositiveIntegerField(null=True, blank=True)
    annual_revenue = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    description = models.TextField(blank=True)

    class Meta(OwnedModel.Meta):
        ordering = ["name"]
        permissions = [("view_all_account", "Can view all account records regardless of owner")]

    def __str__(self):
        return self.name


class Contact(OwnedModel):
    """A person at an Account."""

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, db_index=True)
    phone = models.CharField(max_length=32, blank=True)
    title = models.CharField(max_length=128, blank=True)
    account = models.ForeignKey(
        Account, on_delete=models.CASCADE, related_name="contacts", null=True, blank=True
    )
    is_primary = models.BooleanField(
        default=False, help_text="Primary contact for their Account (enforced in services.py, not DB)."
    )

    class Meta(OwnedModel.Meta):
        ordering = ["last_name", "first_name"]
        permissions = [("view_all_contact", "Can view all contact records regardless of owner")]

    def __str__(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()
