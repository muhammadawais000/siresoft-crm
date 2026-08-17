from rest_framework import serializers

from apps.skeletons.import_export.models import ImportJob


class ImportJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImportJob
        fields = [
            "id", "target_model", "file", "status", "row_count",
            "success_count", "error_count", "error_log",
            "created_by", "created_at", "completed_at",
        ]
        read_only_fields = [
            "status", "row_count", "success_count", "error_count",
            "error_log", "created_by", "created_at", "completed_at",
        ]
