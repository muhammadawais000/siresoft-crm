from apps.rbac.scoping import scope_to_owner_unless_privileged


class ScopedAdminMixin:
    """Reuses the same RBAC row-level scoping the API uses (see
    apps.rbac.scoping), so a non-superuser tenant staff member can't see
    more in /admin/ than the API would show them."""

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return scope_to_owner_unless_privileged(qs, request.user)
