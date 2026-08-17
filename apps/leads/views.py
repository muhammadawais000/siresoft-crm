from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.leads import selectors, services
from apps.leads.serializers import (
    LeadAssignSerializer,
    LeadConvertSerializer,
    LeadSerializer,
)


class LeadViewSet(viewsets.ModelViewSet):
    serializer_class = LeadSerializer
    filterset_fields = ["status", "source", "owner"]
    search_fields = ["first_name", "last_name", "email", "company_name"]
    ordering_fields = ["created_at", "score"]

    def get_queryset(self):
        return selectors.get_leads_for_user(self.request.user)

    def perform_create(self, serializer):
        lead = services.create_lead(actor=self.request.user, **serializer.validated_data)
        serializer.instance = lead

    @action(detail=True, methods=["post"])
    def convert(self, request, pk=None):
        lead = self.get_object()
        input_serializer = LeadConvertSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)
        result = services.convert_lead(lead, actor=request.user, **input_serializer.validated_data)
        return Response({
            "account_id": result.account.id,
            "contact_id": result.contact.id,
            "deal_id": result.deal.id if result.deal else None,
        })

    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        lead = self.get_object()
        input_serializer = LeadAssignSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)
        services.assign_owner(lead, new_owner=input_serializer.validated_data["new_owner"], actor=request.user)
        lead.refresh_from_db()
        return Response(LeadSerializer(lead).data)
