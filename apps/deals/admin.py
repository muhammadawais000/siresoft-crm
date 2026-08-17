from django.contrib import admin

from apps.activities.admin import activity_inline, note_inline, task_inline
from apps.deals.models import Deal, DealStageHistory, Pipeline, PipelineStage
from apps.rbac.admin_mixins import ScopedAdminMixin


class PipelineStageInline(admin.TabularInline):
    model = PipelineStage
    extra = 1
    fields = ["name", "order", "probability", "is_won", "is_lost"]


@admin.register(Pipeline)
class PipelineAdmin(admin.ModelAdmin):
    list_display = ["name", "is_default"]
    inlines = [PipelineStageInline]


class DealStageHistoryInline(admin.TabularInline):
    model = DealStageHistory
    extra = 0
    fields = ["from_stage", "to_stage", "changed_by", "notes", "created_at"]
    readonly_fields = fields
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Deal)
class DealAdmin(ScopedAdminMixin, admin.ModelAdmin):
    list_display = ["name", "account", "stage", "amount", "status", "owner", "expected_close_date"]
    list_filter = ["status", "pipeline", "stage"]
    search_fields = ["name", "account__name"]
    inlines = [
        DealStageHistoryInline,
        task_inline("deal"),
        note_inline("deal"),
        activity_inline("deal"),
    ]
