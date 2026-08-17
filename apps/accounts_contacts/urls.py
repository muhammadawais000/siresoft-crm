from rest_framework.routers import DefaultRouter

from apps.accounts_contacts.views import AccountViewSet, ContactViewSet

router = DefaultRouter()
router.register("accounts", AccountViewSet, basename="account")
router.register("contacts", ContactViewSet, basename="contact")

urlpatterns = router.urls
