from django.apps import AppConfig


class NotificationsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.skeletons.notifications"
    label = "notifications"

    def ready(self):
        from apps.skeletons.notifications import signals  # noqa: F401
