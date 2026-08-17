from rest_framework.routers import DefaultRouter

from apps.skeletons.audit_log.views import AuditLogEntryViewSet

router = DefaultRouter()
router.register("audit-log", AuditLogEntryViewSet, basename="auditlogentry")

urlpatterns = router.urls
