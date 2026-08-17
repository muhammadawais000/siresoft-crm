from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Tenant-scoped staff account. Isolated per schema by django-tenants —
    there is no cross-tenant users table."""

    phone = models.CharField(max_length=32, blank=True)
    title = models.CharField(max_length=128, blank=True)

    def __str__(self):
        return self.get_full_name() or self.username
