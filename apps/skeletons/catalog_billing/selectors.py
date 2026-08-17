from apps.rbac.scoping import scope_to_owner_unless_privileged
from apps.skeletons.catalog_billing.models import Product, Quote
from apps.users.models import User


def get_quotes_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(
        Quote.objects.select_related("account", "deal").prefetch_related("line_items"), user
    )
    return qs.filter(**filters) if filters else qs


def get_active_products(**filters):
    qs = Product.objects.filter(is_active=True)
    return qs.filter(**filters) if filters else qs
