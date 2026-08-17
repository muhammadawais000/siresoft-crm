from django.contrib import admin

from apps.rbac.admin_mixins import ScopedAdminMixin
from apps.skeletons.ticketing.models import Ticket, TicketComment


class TicketCommentInline(admin.TabularInline):
    model = TicketComment
    extra = 0
    fields = ["author", "body", "created_at"]
    readonly_fields = ["created_at"]


@admin.register(Ticket)
class TicketAdmin(ScopedAdminMixin, admin.ModelAdmin):
    list_display = ["subject", "status", "priority", "account", "assigned_to", "created_at"]
    list_filter = ["status", "priority"]
    search_fields = ["subject", "description"]
    inlines = [TicketCommentInline]
