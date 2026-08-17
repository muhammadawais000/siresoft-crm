import logging

from celery import shared_task

from apps.core.celery_base import TenantAwareTask

logger = logging.getLogger(__name__)


@shared_task(base=TenantAwareTask)
def notify_deal_stage_changed_task(
    schema_name: str, deal_id: int, old_stage_id: int | None, new_stage_id: int
):
    """Proof-of-pattern notification task. In this pass it just logs — the
    Phase 2 Notifications module becomes the real consumer, and the Phase 2
    Integration Layer will fire outbound webhooks from this same event."""
    from apps.deals.models import Deal

    deal = Deal.objects.select_related("owner").get(pk=deal_id)
    logger.info(
        "Deal %s (%s) moved from stage %s to stage %s",
        deal.id, deal.name, old_stage_id, new_stage_id,
    )
