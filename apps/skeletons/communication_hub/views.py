from rest_framework import viewsets

from apps.skeletons.communication_hub import selectors, services
from apps.skeletons.communication_hub.serializers import CommunicationLogSerializer


class CommunicationLogViewSet(viewsets.ModelViewSet):
    serializer_class = CommunicationLogSerializer
    filterset_fields = ["direction", "channel", "lead", "contact", "account", "deal"]

    def get_queryset(self):
        return selectors.get_communications_for_user(self.request.user)

    def perform_create(self, serializer):
        log = services.log_communication(actor=self.request.user, **serializer.validated_data)
        serializer.instance = log
