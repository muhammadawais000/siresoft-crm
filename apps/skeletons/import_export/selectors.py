from apps.skeletons.import_export.models import ImportJob
from apps.users.models import User


def get_import_jobs_for_user(user: User, **filters):
    qs = ImportJob.objects.all() if user.is_superuser else ImportJob.objects.filter(created_by=user)
    return qs.filter(**filters) if filters else qs
