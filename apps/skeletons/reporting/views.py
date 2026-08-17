from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.skeletons.reporting import selectors, services
from apps.skeletons.reporting.serializers import SavedReportSerializer


class SavedReportViewSet(viewsets.ModelViewSet):
    serializer_class = SavedReportSerializer

    def get_queryset(self):
        return selectors.get_reports_for_user(self.request.user)

    def perform_create(self, serializer):
        report = services.create_report(actor=self.request.user, **serializer.validated_data)
        serializer.instance = report

    @action(detail=True, methods=["get"])
    def run(self, request, pk=None):
        report = self.get_object()
        return Response(services.run_report(report, request.user))
