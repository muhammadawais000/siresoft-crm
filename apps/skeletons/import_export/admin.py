from django.contrib import admin

from apps.skeletons.import_export.models import ImportJob


@admin.register(ImportJob)
class ImportJobAdmin(admin.ModelAdmin):
    list_display = ["__str__", "status", "row_count", "success_count", "error_count", "created_by", "created_at"]
    list_filter = ["status", "target_model"]
    readonly_fields = ["status", "row_count", "success_count", "error_count", "error_log", "completed_at"]
