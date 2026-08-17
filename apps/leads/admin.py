from django.contrib import admin

from apps.activities.admin import activity_inline, note_inline, task_inline
from apps.leads.models import Lead
from apps.rbac.admin_mixins import ScopedAdminMixin


@admin.register(Lead)
class LeadAdmin(ScopedAdminMixin, admin.ModelAdmin):
    list_display = ["full_name", "company_name", "status", "source", "score", "owner", "created_at"]
    list_filter = ["status", "source"]
    search_fields = ["first_name", "last_name", "email", "company_name"]
    readonly_fields = ["converted_at", "converted_account", "converted_contact", "converted_deal"]
    inlines = [task_inline("lead"), note_inline("lead"), activity_inline("lead")]
