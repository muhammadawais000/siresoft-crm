from rest_framework.routers import DefaultRouter

from apps.skeletons.catalog_billing.views import ProductViewSet, QuoteViewSet

router = DefaultRouter()
router.register("products", ProductViewSet, basename="product")
router.register("quotes", QuoteViewSet, basename="quote")

urlpatterns = router.urls
