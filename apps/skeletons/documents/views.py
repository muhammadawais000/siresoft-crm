from rest_framework import viewsets

from apps.skeletons.documents import selectors, services
from apps.skeletons.documents.serializers import DocumentSerializer


class DocumentViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentSerializer
    filterset_fields = ["lead", "contact", "account", "deal"]

    def get_queryset(self):
        return selectors.get_documents_for_user(self.request.user)

    def perform_create(self, serializer):
        document = services.upload_document(actor=self.request.user, **serializer.validated_data)
        serializer.instance = document
