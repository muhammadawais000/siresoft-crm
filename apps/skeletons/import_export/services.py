from django.db import connection

from apps.skeletons.import_export.models import ImportJob
from apps.users.models import User


def create_import_job(*, file, target_model: str, actor: User) -> ImportJob:
    from apps.skeletons.import_export.tasks import process_import_job_task

    job = ImportJob.objects.create(target_model=target_model, file=file, created_by=actor)
    process_import_job_task.delay(schema_name=connection.schema_name, job_id=job.id)
    return job
