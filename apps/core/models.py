from django.conf import settings
from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class OwnedModel(TimeStampedModel):
    """Base for every record that participates in RBAC row-level scoping
    (see apps.rbac.scoping.scope_to_owner_unless_privileged).

    Concrete subclasses must each declare their own
    `permissions = [("view_all_<model>", "...")]` in their own Meta —
    Django's `%(class)s` interpolation in an *abstract* base's
    Meta.permissions does not reliably expand per-subclass once a concrete
    subclass declares its own explicit `class Meta(OwnedModel.Meta)`; it
    was verified (via a seeded-permissions check) to leave the literal,
    unexpanded string "view_all_%(class)s" in the database instead of e.g.
    "view_all_lead". Spelling the codename out per model, as every other
    model in this project already does, avoids that footgun."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="owned_%(class)ss",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="+",
    )

    class Meta:
        abstract = True
