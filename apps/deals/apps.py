from django.apps import AppConfig


class DealsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.deals"
    label = "deals"

    def ready(self):
        from apps.deals import signals  # noqa: F401
