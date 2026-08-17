import csv
import io
import logging

from celery import shared_task
from django.utils import timezone

from apps.core.celery_base import TenantAwareTask

logger = logging.getLogger(__name__)


@shared_task(base=TenantAwareTask)
def process_import_job_task(schema_name: str, job_id: int):
    """Routes every imported row through leads.services.create_lead — the
    same validated, event-dispatching path a manually created Lead goes
    through (auto-scored via the lead_created event, etc.), rather than
    bulk-inserting rows directly."""
    from apps.leads.services import create_lead
    from apps.skeletons.import_export.models import ImportJob, ImportJobStatus

    job = ImportJob.objects.select_related("created_by").get(pk=job_id)
    job.status = ImportJobStatus.PROCESSING
    job.save(update_fields=["status"])

    errors = []
    success_count = 0
    row_count = 0

    # Always open in binary mode and let TextIOWrapper do the decoding —
    # job.file.open("r") doesn't reliably hand back a str-yielding stream
    # across storage backends, which broke csv.DictReader (it needs
    # read() to return str, not bytes).
    with job.file.open("rb") as f:
        reader = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8"))
        for i, row in enumerate(reader, start=1):
            row_count += 1
            try:
                if job.target_model == "lead":
                    create_lead(
                        actor=job.created_by,
                        first_name=row.get("first_name", "").strip(),
                        last_name=row.get("last_name", "").strip(),
                        email=row.get("email", "").strip(),
                        phone=row.get("phone", "").strip(),
                        company_name=row.get("company_name", "").strip(),
                        job_title=row.get("job_title", "").strip(),
                        source=row.get("source", "import").strip() or "import",
                    )
                success_count += 1
            except Exception as exc:  # noqa: BLE001 — one bad row must not abort the whole import
                errors.append(f"Row {i}: {exc}")

    job.row_count = row_count
    job.success_count = success_count
    job.error_count = len(errors)
    job.error_log = "\n".join(errors[:200])
    job.status = ImportJobStatus.COMPLETED if not errors or success_count else ImportJobStatus.FAILED
    job.completed_at = timezone.now()
    job.save(update_fields=["row_count", "success_count", "error_count", "error_log", "status", "completed_at"])
