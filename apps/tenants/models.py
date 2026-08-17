from django.db import models
from django_tenants.models import DomainMixin, TenantMixin


class Client(TenantMixin):
    """A tenant organization. Lives in the public schema; owns a dedicated
    Postgres schema (named after `schema_name`) holding all TENANT_APPS data."""

    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    auto_create_schema = True
    auto_drop_schema = False

    def __str__(self):
        return self.name


class Domain(DomainMixin):
    """Maps a hostname (e.g. acme.yourcrm.com) to a Client's schema."""
