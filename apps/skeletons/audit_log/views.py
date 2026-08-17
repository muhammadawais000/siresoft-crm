from rest_framework import mixins, viewsets

from apps.skeletons.audit_log import selectors
from apps.skeletons.audit_log.serializers import AuditLogEntrySerializer


class AuditLogEntryViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = AuditLogEntrySerializer
    filterset_fields = ["event_name"]

    def get_queryset(self):
        return selectors.get_all_entries()
