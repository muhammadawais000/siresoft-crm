from apps.rbac.scoping import scope_to_owner_unless_privileged
from apps.skeletons.reporting.models import SavedReport
from apps.users.models import User


def get_reports_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(SavedReport.objects.all(), user)
    return qs.filter(**filters) if filters else qs
