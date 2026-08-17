from django.contrib import admin

from apps.activities.models import Activity, Note, Task
from apps.rbac.admin_mixins import ScopedAdminMixin
from apps.rbac.scoping import scope_to_owner_unless_privileged


@admin.register(Task)
class TaskAdmin(ScopedAdminMixin, admin.ModelAdmin):
    list_display = ["title", "status", "priority", "due_date", "assigned_to", "owner"]
    list_filter = ["status", "priority"]
    search_fields = ["title"]


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ["__str__", "author", "created_at"]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return scope_to_owner_unless_privileged(qs, request.user, owner_field="author")


@admin.register(Activity)
class ActivityAdmin(ScopedAdminMixin, admin.ModelAdmin):
    list_display = ["subject", "type", "occurred_at", "owner"]
    list_filter = ["type"]
    search_fields = ["subject"]


def _attachable_inline(model, fk_name, extra_fields, readonly_fields=()):
    """Factory for a TabularInline scoped to one of the 4 attachable FKs
    (lead/contact/account/deal), used on LeadAdmin/ContactAdmin/
    AccountAdmin/DealAdmin so activity history shows inline on each."""

    class _Inline(admin.TabularInline):
        pass

    _Inline.model = model
    _Inline.fk_name = fk_name
    _Inline.fields = extra_fields
    _Inline.readonly_fields = readonly_fields
    _Inline.extra = 0
    _Inline.__name__ = f"{model.__name__}{fk_name.capitalize()}Inline"
    return _Inline


def task_inline(fk_name):
    return _attachable_inline(Task, fk_name, ["title", "status", "priority", "due_date", "assigned_to"])


def note_inline(fk_name):
    return _attachable_inline(Note, fk_name, ["body", "author", "created_at"], readonly_fields=["created_at"])


def activity_inline(fk_name):
    return _attachable_inline(Activity, fk_name, ["type", "subject", "occurred_at", "owner"])
