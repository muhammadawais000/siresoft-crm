from django.contrib import admin

from apps.accounts_contacts.models import Account, Contact
from apps.activities.admin import activity_inline, note_inline, task_inline
from apps.rbac.admin_mixins import ScopedAdminMixin


class ContactInline(admin.TabularInline):
    model = Contact
    extra = 0
    fields = ["first_name", "last_name", "email", "phone", "is_primary"]


@admin.register(Account)
class AccountAdmin(ScopedAdminMixin, admin.ModelAdmin):
    list_display = ["name", "industry", "owner", "annual_revenue", "created_at"]
    list_filter = ["industry"]
    search_fields = ["name", "website"]
    inlines = [ContactInline, task_inline("account"), note_inline("account"), activity_inline("account")]


@admin.register(Contact)
class ContactAdmin(ScopedAdminMixin, admin.ModelAdmin):
    list_display = ["full_name", "account", "email", "phone", "is_primary", "owner"]
    list_filter = ["is_primary"]
    search_fields = ["first_name", "last_name", "email"]
    inlines = [task_inline("contact"), note_inline("contact"), activity_inline("contact")]
