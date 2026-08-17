from django.db import models

from apps.accounts_contacts.models import Account
from apps.core.models import OwnedModel, TimeStampedModel
from apps.deals.models import Deal


class Product(TimeStampedModel):
    name = models.CharField(max_length=255)
    sku = models.CharField(max_length=64, unique=True)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.sku})"


class QuoteStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    SENT = "sent", "Sent"
    ACCEPTED = "accepted", "Accepted"
    REJECTED = "rejected", "Rejected"


class Quote(OwnedModel):
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="quotes")
    deal = models.ForeignKey(Deal, on_delete=models.SET_NULL, related_name="quotes", null=True, blank=True)
    status = models.CharField(max_length=16, choices=QuoteStatus.choices, default=QuoteStatus.DRAFT)
    valid_until = models.DateField(null=True, blank=True)

    class Meta(OwnedModel.Meta):
        ordering = ["-created_at"]
        permissions = [("view_all_quote", "Can view all quote records regardless of owner")]

    def __str__(self):
        return f"Quote #{self.pk} — {self.account}"

    @property
    def total_amount(self):
        return sum((li.quantity * li.unit_price for li in self.line_items.all()), start=0)


class QuoteLineItem(models.Model):
    quote = models.ForeignKey(Quote, on_delete=models.CASCADE, related_name="line_items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="+")
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(
        max_digits=12, decimal_places=2, help_text="Snapshot of the product's price when added."
    )

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    @property
    def line_total(self):
        return self.quantity * self.unit_price
