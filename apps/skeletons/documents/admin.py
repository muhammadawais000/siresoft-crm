from django.contrib import admin

from apps.rbac.scoping import scope_to_owner_unless_privileged
from apps.skeletons.documents.models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ["name", "uploaded_by", "created_at"]
    search_fields = ["name"]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return scope_to_owner_unless_privileged(qs, request.user, owner_field="uploaded_by")
