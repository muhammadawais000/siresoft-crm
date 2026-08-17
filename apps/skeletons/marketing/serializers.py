from rest_framework import serializers

from apps.skeletons.marketing.models import Campaign, CampaignMember


class CampaignMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = CampaignMember
        fields = ["id", "campaign", "lead", "status", "created_at"]


class CampaignSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = [
            "id", "name", "type", "status", "start_date", "end_date",
            "budget", "description", "owner", "created_by", "created_at", "updated_at",
        ]
        read_only_fields = ["owner", "created_by", "created_at", "updated_at"]
