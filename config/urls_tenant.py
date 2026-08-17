from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/v1/", include("apps.leads.urls")),
    path("api/v1/", include("apps.accounts_contacts.urls")),
    path("api/v1/", include("apps.deals.urls")),
    path("api/v1/", include("apps.activities.urls")),
    path("api/v1/", include("apps.skeletons.ticketing.urls")),
    path("api/v1/", include("apps.skeletons.marketing.urls")),
    path("api/v1/", include("apps.skeletons.catalog_billing.urls")),
    path("api/v1/", include("apps.skeletons.documents.urls")),
    path("api/v1/", include("apps.skeletons.notifications.urls")),
    path("api/v1/", include("apps.skeletons.workflow_engine.urls")),
    path("api/v1/", include("apps.skeletons.audit_log.urls")),
    path("api/v1/", include("apps.skeletons.integrations.urls")),
    path("api/v1/", include("apps.skeletons.communication_hub.urls")),
    path("api/v1/", include("apps.skeletons.reporting.urls")),
    path("api/v1/", include("apps.skeletons.import_export.urls")),

    path("login/", auth_views.LoginView.as_view(template_name="webui/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", include("apps.webui.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
