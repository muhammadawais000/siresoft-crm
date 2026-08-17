from rest_framework import serializers

from apps.skeletons.reporting.models import SavedReport


class SavedReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = SavedReport
        fields = ["id", "name", "report_type", "owner", "created_by", "created_at"]
        read_only_fields = ["owner", "created_by", "created_at"]
