from rest_framework.routers import DefaultRouter

from apps.deals.views import DealViewSet, PipelineViewSet

router = DefaultRouter()
router.register("pipelines", PipelineViewSet, basename="pipeline")
router.register("deals", DealViewSet, basename="deal")

urlpatterns = router.urls
