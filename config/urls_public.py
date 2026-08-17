from django.urls import path
from django.views.generic import RedirectView

from apps.tenants.views import signup_view

# Public schema (no per-tenant data lives here). No Django Admin on this
# schema — see the NOTE in config/settings/base.py: AUTH_USER_MODEL is
# tenant-scoped, so django.contrib.admin can't run against the public
# schema. This is also where the self-service signup flow lives, since
# Client/Domain (the tenant records themselves) only exist in `public`.
urlpatterns = [
    path("", RedirectView.as_view(pattern_name="signup", permanent=False)),
    path("signup/", signup_view, name="signup"),
]
