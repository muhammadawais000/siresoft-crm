from apps.rbac.scoping import scope_to_owner_unless_privileged
from apps.skeletons.marketing.models import Campaign
from apps.users.models import User


def get_campaigns_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(Campaign.objects.all(), user)
    return qs.filter(**filters) if filters else qs
