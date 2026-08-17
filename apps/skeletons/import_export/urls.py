from rest_framework.routers import DefaultRouter

from apps.skeletons.import_export.views import ImportJobViewSet

router = DefaultRouter()
router.register("import-jobs", ImportJobViewSet, basename="importjob")

urlpatterns = router.urls
