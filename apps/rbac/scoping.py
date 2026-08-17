def scope_to_owner_unless_privileged(qs, user, owner_field: str = "owner"):
    """Every selector's row-level scoping call. If the user holds the
    model's `view_all_<model>` permission (granted to Admin/Sales Manager
    at provisioning) or is a superuser, returns the full queryset;
    otherwise restricts to rows the user owns."""
    if user.is_superuser:
        return qs

    app_label = qs.model._meta.app_label
    model_name = qs.model._meta.model_name
    if user.has_perm(f"{app_label}.view_all_{model_name}"):
        return qs

    return qs.filter(**{owner_field: user})
