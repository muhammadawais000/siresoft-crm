from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.leads.models import Lead
from apps.skeletons.marketing import selectors, services
from apps.skeletons.marketing.serializers import CampaignSerializer


class CampaignViewSet(viewsets.ModelViewSet):
    serializer_class = CampaignSerializer
    filterset_fields = ["type", "status"]
    search_fields = ["name"]
    ordering_fields = ["created_at", "start_date"]

    def get_queryset(self):
        return selectors.get_campaigns_for_user(self.request.user)

    def perform_create(self, serializer):
        campaign = services.create_campaign(actor=self.request.user, **serializer.validated_data)
        serializer.instance = campaign

    @action(detail=True, methods=["post"], url_path="add-lead")
    def add_lead(self, request, pk=None):
        campaign = self.get_object()
        lead = Lead.objects.get(pk=request.data.get("lead_id"))
        member = services.add_lead_to_campaign(campaign, lead)
        return Response({"member_id": member.id, "status": member.status})
