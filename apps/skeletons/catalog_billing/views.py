from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.skeletons.catalog_billing import selectors, services
from apps.skeletons.catalog_billing.models import Product
from apps.skeletons.catalog_billing.serializers import ProductSerializer, QuoteSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filterset_fields = ["is_active"]
    search_fields = ["name", "sku"]


class QuoteViewSet(viewsets.ModelViewSet):
    serializer_class = QuoteSerializer
    filterset_fields = ["status", "account", "deal"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        return selectors.get_quotes_for_user(self.request.user)

    def perform_create(self, serializer):
        quote = services.create_quote(actor=self.request.user, **serializer.validated_data)
        serializer.instance = quote

    @action(detail=True, methods=["post"])
    def send(self, request, pk=None):
        quote = self.get_object()
        services.send_quote(quote)
        return Response(QuoteSerializer(quote).data)

    @action(detail=True, methods=["post"])
    def accept(self, request, pk=None):
        quote = self.get_object()
        services.accept_quote(quote)
        return Response(QuoteSerializer(quote).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        quote = self.get_object()
        services.reject_quote(quote)
        return Response(QuoteSerializer(quote).data)
