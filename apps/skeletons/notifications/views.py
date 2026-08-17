from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.rbac.permissions import IsTenantMember
from apps.skeletons.notifications import selectors, services
from apps.skeletons.notifications.serializers import NotificationSerializer


class NotificationViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """Notifications are a personal inbox, not a role-gated business
    object — every authenticated user can see/manage their own regardless
    of Group permissions, so this skips the usual HasModelPermission gate
    (the queryset is already hard-scoped to request.user in selectors)."""

    serializer_class = NotificationSerializer
    permission_classes = [IsTenantMember]

    def get_queryset(self):
        return selectors.get_notifications_for_user(self.request.user)

    @action(detail=True, methods=["post"], url_path="mark-read")
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        services.mark_read(notification)
        return Response(NotificationSerializer(notification).data)

    @action(detail=False, methods=["post"], url_path="mark-all-read")
    def mark_all_read(self, request):
        services.mark_all_read(request.user)
        return Response({"status": "ok"})
