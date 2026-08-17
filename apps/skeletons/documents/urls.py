from rest_framework.routers import DefaultRouter

from apps.skeletons.documents.views import DocumentViewSet

router = DefaultRouter()
router.register("documents", DocumentViewSet, basename="document")

urlpatterns = router.urls
