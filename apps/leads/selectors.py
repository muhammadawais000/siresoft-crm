from apps.leads.models import Lead
from apps.rbac.scoping import scope_to_owner_unless_privileged
from apps.users.models import User


def get_leads_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(Lead.objects.all(), user)
    return qs.filter(**filters) if filters else qs
