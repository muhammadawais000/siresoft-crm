from django.contrib.auth.models import Group


class Role(Group):
    """Admin-facing alias for Group — no second table. Exists purely so the
    Django Admin can present 'Roles' with CRM-friendly naming."""

    class Meta:
        proxy = True
        verbose_name = "Role"
        verbose_name_plural = "Roles"
