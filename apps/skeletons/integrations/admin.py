from django.contrib import admin

from apps.skeletons.integrations.models import WebhookDeliveryLog, WebhookEndpoint


class WebhookDeliveryLogInline(admin.TabularInline):
    model = WebhookDeliveryLog
    extra = 0
    fields = ["event_name", "response_status", "success", "error", "delivered_at"]
    readonly_fields = fields
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(WebhookEndpoint)
class WebhookEndpointAdmin(admin.ModelAdmin):
    list_display = ["name", "event_name", "target_url", "is_active"]
    list_filter = ["event_name", "is_active"]
    inlines = [WebhookDeliveryLogInline]
