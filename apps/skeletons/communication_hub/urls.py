from rest_framework.routers import DefaultRouter

from apps.skeletons.communication_hub.views import CommunicationLogViewSet

router = DefaultRouter()
router.register("communications", CommunicationLogViewSet, basename="communicationlog")

urlpatterns = router.urls
