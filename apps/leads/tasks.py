import logging

from celery import shared_task

from apps.core.celery_base import TenantAwareTask

logger = logging.getLogger(__name__)


@shared_task(base=TenantAwareTask)
def score_lead_task(schema_name: str, lead_id: int):
    from apps.leads.models import Lead
    from apps.leads.services import recalculate_score

    lead = Lead.objects.get(pk=lead_id)
    lead.score = recalculate_score(lead)
    lead.save(update_fields=["score"])


@shared_task(base=TenantAwareTask)
def notify_lead_assigned_task(schema_name: str, lead_id: int, assignee_id: int):
    """Proof-of-pattern notification task — logs for now. The Phase 2
    Notifications module becomes the real consumer of this event."""
    from apps.leads.models import Lead
    from apps.users.models import User

    lead = Lead.objects.get(pk=lead_id)
    assignee = User.objects.get(pk=assignee_id)
    logger.info("Lead %s (%s) assigned to %s", lead.id, lead.full_name, assignee)
