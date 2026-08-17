from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts_contacts import selectors, services
from apps.accounts_contacts.models import Account, Contact
from apps.accounts_contacts.serializers import AccountSerializer, ContactSerializer


class AccountViewSet(viewsets.ModelViewSet):
    serializer_class = AccountSerializer
    filterset_fields = ["industry"]
    search_fields = ["name", "website"]
    ordering_fields = ["name", "created_at", "annual_revenue"]

    def get_queryset(self):
        return selectors.get_accounts_for_user(self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user, created_by=self.request.user)


class ContactViewSet(viewsets.ModelViewSet):
    serializer_class = ContactSerializer
    filterset_fields = ["account", "is_primary"]
    search_fields = ["first_name", "last_name", "email"]
    ordering_fields = ["last_name", "created_at"]

    def get_queryset(self):
        return selectors.get_contacts_for_user(self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user, created_by=self.request.user)

    @action(detail=True, methods=["post"], url_path="set-primary")
    def set_primary(self, request, pk=None):
        contact = self.get_object()
        services.set_primary_contact(contact, actor=request.user)
        return Response(ContactSerializer(contact).data)
