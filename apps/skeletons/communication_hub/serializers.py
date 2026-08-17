from rest_framework import serializers

from apps.skeletons.communication_hub.models import CommunicationLog


class CommunicationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommunicationLog
        fields = [
            "id", "direction", "channel", "subject", "body", "logged_by",
            "lead", "contact", "account", "deal", "created_at",
        ]
        read_only_fields = ["logged_by", "created_at"]
