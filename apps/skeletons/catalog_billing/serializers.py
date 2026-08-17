from rest_framework import serializers

from apps.skeletons.catalog_billing.models import Product, Quote, QuoteLineItem


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "name", "sku", "unit_price", "description", "is_active"]


class QuoteLineItemSerializer(serializers.ModelSerializer):
    line_total = serializers.ReadOnlyField()

    class Meta:
        model = QuoteLineItem
        fields = ["id", "quote", "product", "quantity", "unit_price", "line_total"]
        read_only_fields = ["unit_price"]


class QuoteSerializer(serializers.ModelSerializer):
    line_items = QuoteLineItemSerializer(many=True, read_only=True)
    total_amount = serializers.ReadOnlyField()

    class Meta:
        model = Quote
        fields = [
            "id", "account", "deal", "status", "valid_until", "line_items",
            "total_amount", "owner", "created_by", "created_at", "updated_at",
        ]
        read_only_fields = ["status", "owner", "created_by", "created_at", "updated_at"]
