from apps.rbac.scoping import scope_to_owner_unless_privileged
from apps.skeletons.ticketing.models import Ticket
from apps.users.models import User


def get_tickets_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(
        Ticket.objects.select_related("account", "contact", "assigned_to"), user
    )
    return qs.filter(**filters) if filters else qs
