from rest_framework import serializers

from apps.skeletons.notifications.models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "verb", "description", "url", "is_read", "created_at"]
        read_only_fields = fields
