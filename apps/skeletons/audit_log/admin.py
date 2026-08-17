from django.contrib import admin

from apps.skeletons.audit_log.models import AuditLogEntry


@admin.register(AuditLogEntry)
class AuditLogEntryAdmin(admin.ModelAdmin):
    list_display = ["event_name", "summary", "actor", "created_at"]
    list_filter = ["event_name"]
    readonly_fields = ["actor", "event_name", "summary", "payload", "created_at"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
