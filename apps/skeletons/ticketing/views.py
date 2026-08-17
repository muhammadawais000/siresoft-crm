from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.skeletons.ticketing import selectors, services
from apps.skeletons.ticketing.serializers import TicketCommentSerializer, TicketSerializer


class TicketViewSet(viewsets.ModelViewSet):
    serializer_class = TicketSerializer
    filterset_fields = ["status", "priority", "account", "assigned_to"]
    search_fields = ["subject", "description"]
    ordering_fields = ["created_at", "priority"]

    def get_queryset(self):
        return selectors.get_tickets_for_user(self.request.user)

    def perform_create(self, serializer):
        ticket = services.create_ticket(actor=self.request.user, **serializer.validated_data)
        serializer.instance = ticket

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        ticket = self.get_object()
        services.resolve_ticket(ticket, actor=request.user)
        ticket.refresh_from_db()
        return Response(TicketSerializer(ticket).data)

    @action(detail=True, methods=["post"])
    def close(self, request, pk=None):
        ticket = self.get_object()
        services.close_ticket(ticket, actor=request.user)
        ticket.refresh_from_db()
        return Response(TicketSerializer(ticket).data)

    @action(detail=True, methods=["post"])
    def add_comment(self, request, pk=None):
        ticket = self.get_object()
        comment = services.add_comment(ticket, author=request.user, body=request.data.get("body", ""))
        return Response(TicketCommentSerializer(comment).data)
