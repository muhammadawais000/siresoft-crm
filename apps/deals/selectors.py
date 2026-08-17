from django.db.models import Sum

from apps.deals.models import Deal, DealStatus
from apps.rbac.scoping import scope_to_owner_unless_privileged
from apps.users.models import User


def get_deals_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(
        Deal.objects.select_related("account", "primary_contact", "pipeline", "stage"), user
    )
    return qs.filter(**filters) if filters else qs


def forecast_open_amount_by_stage(user: User):
    """Basic forecasting: sum of open Deal amounts grouped by stage, scoped
    to what the user is allowed to see. Deeper forecasting (probability-
    weighted, time-windowed) belongs to the Phase 2 Reporting module."""
    qs = get_deals_for_user(user, status=DealStatus.OPEN)
    return qs.values("stage__name").annotate(total_amount=Sum("amount")).order_by("stage__order")
