from django.contrib import admin

from apps.rbac.admin_mixins import ScopedAdminMixin
from apps.skeletons.reporting.models import SavedReport


@admin.register(SavedReport)
class SavedReportAdmin(ScopedAdminMixin, admin.ModelAdmin):
    list_display = ["name", "report_type", "owner", "created_at"]
    list_filter = ["report_type"]
