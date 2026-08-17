from rest_framework.routers import DefaultRouter

from apps.activities.views import ActivityViewSet, NoteViewSet, TaskViewSet

router = DefaultRouter()
router.register("tasks", TaskViewSet, basename="task")
router.register("notes", NoteViewSet, basename="note")
router.register("activities", ActivityViewSet, basename="activity")

urlpatterns = router.urls
