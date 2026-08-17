from django.apps import AppConfig


class IntegrationsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.skeletons.integrations"
    label = "integrations"

    def ready(self):
        from apps.skeletons.integrations import signals  # noqa: F401
