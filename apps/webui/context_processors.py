from apps.users.models import User


def webui_globals(request):
    """Injected into every template's context (registered in
    TEMPLATES.OPTIONS.context_processors): the tenant's user list used by
    the assigned_to dropdown on the quick-add Task form (shown on every
    detail page's Notes/Tasks/Activities panel), and the unread
    notification count shown as a badge in the topbar — avoids repeating
    either in every view."""
    if not getattr(request, "user", None) or not request.user.is_authenticated:
        return {}

    from apps.skeletons.notifications.selectors import unread_count_for_user

    return {
        "users": User.objects.all().order_by("username"),
        "unread_notification_count": unread_count_for_user(request.user),
    }
