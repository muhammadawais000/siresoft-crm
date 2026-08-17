from rest_framework.routers import DefaultRouter

from apps.skeletons.integrations.views import WebhookEndpointViewSet

router = DefaultRouter()
router.register("webhooks", WebhookEndpointViewSet, basename="webhookendpoint")

urlpatterns = router.urls
