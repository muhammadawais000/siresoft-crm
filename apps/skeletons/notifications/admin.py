from django.contrib import admin

from apps.skeletons.notifications.models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ["verb", "recipient", "is_read", "created_at"]
    list_filter = ["is_read"]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(recipient=request.user)
