from django.contrib import admin

from apps.rbac.admin_mixins import ScopedAdminMixin
from apps.skeletons.marketing.models import Campaign, CampaignMember


class CampaignMemberInline(admin.TabularInline):
    model = CampaignMember
    extra = 0
    fields = ["lead", "status"]


@admin.register(Campaign)
class CampaignAdmin(ScopedAdminMixin, admin.ModelAdmin):
    list_display = ["name", "type", "status", "start_date", "end_date", "owner"]
    list_filter = ["type", "status"]
    search_fields = ["name"]
    inlines = [CampaignMemberInline]
