from rest_framework import serializers

from apps.skeletons.documents.models import Document


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = [
            "id", "name", "file", "description", "uploaded_by",
            "lead", "contact", "account", "deal", "created_at",
        ]
        read_only_fields = ["uploaded_by", "created_at"]
