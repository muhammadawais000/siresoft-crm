from rest_framework import serializers

from apps.deals.models import Deal, DealStageHistory, Pipeline, PipelineStage


class PipelineStageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PipelineStage
        fields = ["id", "pipeline", "name", "order", "probability", "is_won", "is_lost"]


class PipelineSerializer(serializers.ModelSerializer):
    stages = PipelineStageSerializer(many=True, read_only=True)

    class Meta:
        model = Pipeline
        fields = ["id", "name", "is_default", "stages"]


class DealStageHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = DealStageHistory
        fields = ["id", "from_stage", "to_stage", "changed_by", "notes", "created_at"]
        read_only_fields = fields


class DealSerializer(serializers.ModelSerializer):
    class Meta:
        model = Deal
        fields = [
            "id", "name", "account", "primary_contact", "pipeline", "stage",
            "amount", "currency", "expected_close_date", "actual_close_date",
            "status", "lost_reason", "owner", "created_by", "created_at", "updated_at",
        ]
        read_only_fields = ["status", "actual_close_date", "owner", "created_by", "created_at", "updated_at"]


class DealMoveStageSerializer(serializers.Serializer):
    stage_id = serializers.PrimaryKeyRelatedField(queryset=PipelineStage.objects.all(), source="stage")
    notes = serializers.CharField(required=False, allow_blank=True, default="")
