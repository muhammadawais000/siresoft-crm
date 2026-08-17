from rest_framework import serializers

from apps.skeletons.workflow_engine.models import WorkflowRule, WorkflowRunLog


class WorkflowRunLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkflowRunLog
        fields = ["id", "event_name", "success", "detail", "triggered_at"]
        read_only_fields = fields


class WorkflowRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkflowRule
        fields = [
            "id", "name", "trigger_event", "is_active", "action_type",
            "action_config", "created_by", "created_at",
        ]
        read_only_fields = ["created_by", "created_at"]
