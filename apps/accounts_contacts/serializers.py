from rest_framework import serializers

from apps.accounts_contacts.models import Account, Contact


class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = [
            "id", "name", "industry", "website", "phone", "billing_address",
            "employee_count", "annual_revenue", "description",
            "owner", "created_by", "created_at", "updated_at",
        ]
        read_only_fields = ["owner", "created_by", "created_at", "updated_at"]


class ContactSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = Contact
        fields = [
            "id", "first_name", "last_name", "full_name", "email", "phone", "title",
            "account", "is_primary", "owner", "created_by", "created_at", "updated_at",
        ]
        read_only_fields = ["owner", "created_by", "created_at", "updated_at"]
