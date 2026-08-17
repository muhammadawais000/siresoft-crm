from django.apps import AppConfig


class WorkflowEngineConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.skeletons.workflow_engine"
    label = "workflow_engine"

    def ready(self):
        from apps.skeletons.workflow_engine import signals  # noqa: F401
