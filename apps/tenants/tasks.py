from celery import shared_task
from django_tenants.utils import schema_context

from apps.tenants.models import Client


@shared_task
def rescore_stale_leads_for_all_tenants():
    """Periodic (celery beat) job. Not tenant-scoped itself — iterates every
    active tenant, entering its schema to find leads needing a score refresh,
    then fans out one `score_lead_task` per lead per tenant."""
    from apps.leads.models import Lead, LeadStatus
    from apps.leads.tasks import score_lead_task

    for client in Client.objects.filter(is_active=True):
        with schema_context(client.schema_name):
            stale_lead_ids = Lead.objects.exclude(status=LeadStatus.CONVERTED).values_list("id", flat=True)
            for lead_id in stale_lead_ids:
                score_lead_task.delay(schema_name=client.schema_name, lead_id=lead_id)
