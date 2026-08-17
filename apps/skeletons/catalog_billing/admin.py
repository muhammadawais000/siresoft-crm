from django.contrib import admin

from apps.rbac.admin_mixins import ScopedAdminMixin
from apps.skeletons.catalog_billing.models import Product, Quote, QuoteLineItem


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "sku", "unit_price", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["name", "sku"]


class QuoteLineItemInline(admin.TabularInline):
    model = QuoteLineItem
    extra = 0
    fields = ["product", "quantity", "unit_price"]


@admin.register(Quote)
class QuoteAdmin(ScopedAdminMixin, admin.ModelAdmin):
    list_display = ["__str__", "account", "status", "total_amount", "owner", "created_at"]
    list_filter = ["status"]
    inlines = [QuoteLineItemInline]
