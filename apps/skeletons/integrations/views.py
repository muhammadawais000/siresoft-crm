from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.skeletons.integrations import selectors, services
from apps.skeletons.integrations.serializers import WebhookEndpointSerializer


class WebhookEndpointViewSet(viewsets.ModelViewSet):
    serializer_class = WebhookEndpointSerializer

    def get_queryset(self):
        return selectors.get_all_webhooks()

    def perform_create(self, serializer):
        endpoint = services.create_webhook(actor=self.request.user, **serializer.validated_data)
        serializer.instance = endpoint

    @action(detail=True, methods=["post"])
    def toggle(self, request, pk=None):
        endpoint = self.get_object()
        services.toggle_webhook(endpoint)
        return Response(WebhookEndpointSerializer(endpoint).data)
