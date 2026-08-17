from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from apps.users.models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("CRM profile", {"fields": ("phone", "title")}),
    )
    list_display = ("username", "email", "first_name", "last_name", "is_staff", "is_active")
