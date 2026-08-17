from django.apps import AppConfig


class AuditLogConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.skeletons.audit_log"
    label = "audit_log"

    def ready(self):
        from apps.skeletons.audit_log import signals  # noqa: F401
