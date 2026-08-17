from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.skeletons.workflow_engine import selectors, services
from apps.skeletons.workflow_engine.serializers import WorkflowRuleSerializer


class WorkflowRuleViewSet(viewsets.ModelViewSet):
    serializer_class = WorkflowRuleSerializer

    def get_queryset(self):
        return selectors.get_all_rules()

    def perform_create(self, serializer):
        rule = services.create_rule(actor=self.request.user, **serializer.validated_data)
        serializer.instance = rule

    @action(detail=True, methods=["post"])
    def toggle(self, request, pk=None):
        rule = self.get_object()
        services.toggle_rule(rule)
        return Response(WorkflowRuleSerializer(rule).data)
