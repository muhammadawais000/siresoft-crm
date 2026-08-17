from apps.rbac.scoping import scope_to_owner_unless_privileged
from apps.skeletons.communication_hub.models import CommunicationLog
from apps.users.models import User


def get_communications_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(CommunicationLog.objects.all(), user, owner_field="logged_by")
    return qs.filter(**filters) if filters else qs
