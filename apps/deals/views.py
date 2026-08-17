from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.deals import selectors, services
from apps.deals.models import Pipeline
from apps.deals.serializers import (
    DealMoveStageSerializer,
    DealSerializer,
    PipelineSerializer,
)


class PipelineViewSet(viewsets.ModelViewSet):
    queryset = Pipeline.objects.prefetch_related("stages")
    serializer_class = PipelineSerializer


class DealViewSet(viewsets.ModelViewSet):
    serializer_class = DealSerializer
    filterset_fields = ["account", "pipeline", "stage", "status", "owner"]
    search_fields = ["name"]
    ordering_fields = ["created_at", "amount", "expected_close_date"]

    def get_queryset(self):
        return selectors.get_deals_for_user(self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user, created_by=self.request.user)

    @action(detail=True, methods=["post"], url_path="move-stage")
    def move_stage(self, request, pk=None):
        deal = self.get_object()
        input_serializer = DealMoveStageSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)
        services.move_deal_stage(
            deal,
            new_stage=input_serializer.validated_data["stage"],
            actor=request.user,
            notes=input_serializer.validated_data.get("notes", ""),
        )
        deal.refresh_from_db()
        return Response(DealSerializer(deal).data)
