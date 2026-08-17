from rest_framework import serializers

from apps.deals.models import Pipeline
from apps.leads.models import Lead
from apps.users.models import User


class LeadSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = Lead
        fields = [
            "id", "first_name", "last_name", "full_name", "email", "phone",
            "company_name", "job_title", "source", "status", "score",
            "owner", "assigned_at", "converted_at",
            "converted_account", "converted_contact", "converted_deal",
            "notes_summary", "created_by", "created_at", "updated_at",
        ]
        read_only_fields = [
            "status", "score", "assigned_at", "converted_at",
            "converted_account", "converted_contact", "converted_deal",
            "owner", "created_by", "created_at", "updated_at",
        ]


class LeadConvertSerializer(serializers.Serializer):
    create_deal = serializers.BooleanField(default=True)
    deal_name = serializers.CharField(required=False, allow_blank=True)
    deal_amount = serializers.DecimalField(max_digits=14, decimal_places=2, required=False)
    pipeline = serializers.PrimaryKeyRelatedField(queryset=Pipeline.objects.all(), required=False)


class LeadAssignSerializer(serializers.Serializer):
    owner_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source="new_owner"
    )
