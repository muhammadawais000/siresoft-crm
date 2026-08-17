from django.contrib import admin

from apps.rbac.scoping import scope_to_owner_unless_privileged
from apps.skeletons.communication_hub.models import CommunicationLog


@admin.register(CommunicationLog)
class CommunicationLogAdmin(admin.ModelAdmin):
    list_display = ["__str__", "direction", "channel", "logged_by", "created_at"]
    list_filter = ["direction", "channel"]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return scope_to_owner_unless_privileged(qs, request.user, owner_field="logged_by")
