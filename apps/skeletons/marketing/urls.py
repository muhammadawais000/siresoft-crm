from rest_framework.routers import DefaultRouter

from apps.skeletons.marketing.views import CampaignViewSet

router = DefaultRouter()
router.register("campaigns", CampaignViewSet, basename="campaign")

urlpatterns = router.urls
