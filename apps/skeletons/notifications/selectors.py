from apps.skeletons.notifications.models import Notification
from apps.users.models import User


def get_notifications_for_user(user: User, **filters):
    """Notifications are inherently private to their recipient — no
    view_all escalation makes sense here, unlike the RBAC-scoped models."""
    qs = Notification.objects.filter(recipient=user)
    return qs.filter(**filters) if filters else qs


def unread_count_for_user(user: User) -> int:
    return Notification.objects.filter(recipient=user, is_read=False).count()
