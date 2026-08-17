from rest_framework.routers import DefaultRouter

from apps.skeletons.workflow_engine.views import WorkflowRuleViewSet

router = DefaultRouter()
router.register("workflow-rules", WorkflowRuleViewSet, basename="workflowrule")

urlpatterns = router.urls
