from rest_framework import viewsets

from apps.skeletons.import_export import selectors, services
from apps.skeletons.import_export.serializers import ImportJobSerializer


class ImportJobViewSet(viewsets.ModelViewSet):
    serializer_class = ImportJobSerializer
    http_method_names = ["get", "post", "head", "options"]  # no edit/delete of an import run

    def get_queryset(self):
        return selectors.get_import_jobs_for_user(self.request.user)

    def perform_create(self, serializer):
        job = services.create_import_job(actor=self.request.user, **serializer.validated_data)
        serializer.instance = job
