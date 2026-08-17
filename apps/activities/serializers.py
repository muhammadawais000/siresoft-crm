from rest_framework import serializers

from apps.activities.models import Activity, Note, Task


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = [
            "id", "title", "description", "due_date", "status", "priority",
            "assigned_to", "owner", "lead", "contact", "account", "deal",
            "created_at", "updated_at",
        ]
        read_only_fields = ["status", "owner", "created_at", "updated_at"]


class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = ["id", "body", "author", "lead", "contact", "account", "deal", "created_at", "updated_at"]
        read_only_fields = ["author", "created_at", "updated_at"]


class ActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Activity
        fields = [
            "id", "type", "subject", "body", "occurred_at", "duration_minutes",
            "owner", "lead", "contact", "account", "deal", "created_at", "updated_at",
        ]
        read_only_fields = ["owner", "created_at", "updated_at"]
