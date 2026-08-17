from rest_framework.routers import DefaultRouter

from apps.skeletons.reporting.views import SavedReportViewSet

router = DefaultRouter()
router.register("reports", SavedReportViewSet, basename="savedreport")

urlpatterns = router.urls
