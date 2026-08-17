from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin
from django.contrib.auth.models import Group

from apps.rbac.models import Role

# Group is still registered by django.contrib.auth's default admin config;
# unregister it so "Roles" (the CRM-friendly proxy) is the only entry point.
if admin.site.is_registered(Group):
    admin.site.unregister(Group)


@admin.register(Role)
class RoleAdmin(GroupAdmin):
    pass
