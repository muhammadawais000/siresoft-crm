from django.contrib import admin

from apps.skeletons.workflow_engine.models import WorkflowRule, WorkflowRunLog


class WorkflowRunLogInline(admin.TabularInline):
    model = WorkflowRunLog
    extra = 0
    fields = ["event_name", "success", "detail", "triggered_at"]
    readonly_fields = fields
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(WorkflowRule)
class WorkflowRuleAdmin(admin.ModelAdmin):
    list_display = ["name", "trigger_event", "action_type", "is_active"]
    list_filter = ["trigger_event", "action_type", "is_active"]
    inlines = [WorkflowRunLogInline]
