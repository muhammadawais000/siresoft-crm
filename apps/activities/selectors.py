from apps.activities.models import Activity, Note, Task
from apps.rbac.scoping import scope_to_owner_unless_privileged
from apps.users.models import User


def get_tasks_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(Task.objects.all(), user)
    return qs.filter(**filters) if filters else qs


def get_notes_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(Note.objects.all(), user, owner_field="author")
    return qs.filter(**filters) if filters else qs


def get_activities_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(Activity.objects.all(), user)
    return qs.filter(**filters) if filters else qs
