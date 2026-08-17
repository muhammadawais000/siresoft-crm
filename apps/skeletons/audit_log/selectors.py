from apps.skeletons.audit_log.models import AuditLogEntry


def get_all_entries(**filters):
    qs = AuditLogEntry.objects.select_related("actor")
    return qs.filter(**filters) if filters else qs
