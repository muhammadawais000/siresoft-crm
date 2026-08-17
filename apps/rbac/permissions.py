from rest_framework.permissions import BasePermission, DjangoModelPermissions


class IsTenantMember(BasePermission):
    """Tenant boundary is already enforced by schema isolation (the request
    only ever reaches this code inside the correct tenant's schema_context).
    This just requires a real, active, authenticated user of that tenant."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_active)


class HasModelPermission(DjangoModelPermissions):
    """DjangoModelPermissions but also requires `view_<model>` on GET —
    DRF's default leaves read access ungated, which we don't want here."""

    perms_map = {
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "OPTIONS": [],
        "HEAD": [],
        "POST": ["%(app_label)s.add_%(model_name)s"],
        "PUT": ["%(app_label)s.change_%(model_name)s"],
        "PATCH": ["%(app_label)s.change_%(model_name)s"],
        "DELETE": ["%(app_label)s.delete_%(model_name)s"],
    }
