from rest_framework import serializers

from apps.skeletons.integrations.models import WebhookEndpoint


class WebhookEndpointSerializer(serializers.ModelSerializer):
    class Meta:
        model = WebhookEndpoint
        fields = ["id", "name", "target_url", "event_name", "is_active", "secret", "created_by", "created_at"]
        read_only_fields = ["created_by", "created_at"]
        extra_kwargs = {"secret": {"write_only": True}}
