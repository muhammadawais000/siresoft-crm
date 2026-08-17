from rest_framework import serializers

from apps.skeletons.audit_log.models import AuditLogEntry


class AuditLogEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLogEntry
        fields = ["id", "actor", "event_name", "summary", "payload", "created_at"]
        read_only_fields = fields
