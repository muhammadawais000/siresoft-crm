from rest_framework import serializers

from apps.skeletons.ticketing.models import Ticket, TicketComment


class TicketCommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = TicketComment
        fields = ["id", "ticket", "author", "body", "created_at"]
        read_only_fields = ["author", "created_at"]


class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = [
            "id", "subject", "description", "status", "priority",
            "account", "contact", "assigned_to", "owner", "created_by",
            "resolved_at", "created_at", "updated_at",
        ]
        read_only_fields = ["status", "resolved_at", "owner", "created_by", "created_at", "updated_at"]
