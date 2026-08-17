from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.activities import selectors, services
from apps.activities.serializers import ActivitySerializer, NoteSerializer, TaskSerializer


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    filterset_fields = ["status", "priority", "assigned_to", "lead", "contact", "account", "deal"]
    ordering_fields = ["due_date", "created_at"]

    def get_queryset(self):
        return selectors.get_tasks_for_user(self.request.user)

    def perform_create(self, serializer):
        task = services.create_task(actor=self.request.user, **serializer.validated_data)
        serializer.instance = task

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        task = self.get_object()
        services.complete_task(task, actor=request.user)
        task.refresh_from_db()
        return Response(TaskSerializer(task).data)


class NoteViewSet(viewsets.ModelViewSet):
    serializer_class = NoteSerializer
    filterset_fields = ["lead", "contact", "account", "deal"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        return selectors.get_notes_for_user(self.request.user)

    def perform_create(self, serializer):
        note = services.create_note(actor=self.request.user, **serializer.validated_data)
        serializer.instance = note


class ActivityViewSet(viewsets.ModelViewSet):
    serializer_class = ActivitySerializer
    filterset_fields = ["type", "lead", "contact", "account", "deal"]
    ordering_fields = ["occurred_at", "created_at"]

    def get_queryset(self):
        return selectors.get_activities_for_user(self.request.user)

    def perform_create(self, serializer):
        activity = services.create_activity(actor=self.request.user, **serializer.validated_data)
        serializer.instance = activity
