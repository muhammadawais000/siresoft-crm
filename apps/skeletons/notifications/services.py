from apps.skeletons.notifications.models import Notification
from apps.users.models import User


def notify(recipient: User, *, verb: str, description: str = "", url: str = "") -> Notification:
    return Notification.objects.create(recipient=recipient, verb=verb, description=description, url=url)


def mark_read(notification: Notification) -> None:
    notification.is_read = True
    notification.save(update_fields=["is_read"])


def mark_all_read(user: User) -> None:
    Notification.objects.filter(recipient=user, is_read=False).update(is_read=True)
