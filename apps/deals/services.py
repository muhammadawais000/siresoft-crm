from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.accounts_contacts.models import Account, Contact
from apps.core import events
from apps.deals.models import Deal, DealStageHistory, DealStatus, Pipeline, PipelineStage
from apps.users.models import User


def get_default_pipeline() -> Pipeline:
    return Pipeline.objects.filter(is_default=True).first() or Pipeline.objects.first()


def create_deal(
    *,
    name: str,
    account: Account,
    actor: User,
    contact: Contact | None = None,
    pipeline: Pipeline | None = None,
    amount: Decimal = Decimal("0"),
    **fields,
) -> Deal:
    pipeline = pipeline or get_default_pipeline()
    first_stage = pipeline.stages.order_by("order").first()
    deal = Deal.objects.create(
        name=name,
        account=account,
        primary_contact=contact,
        pipeline=pipeline,
        stage=first_stage,
        amount=amount,
        owner=actor,
        created_by=actor,
        **fields,
    )
    events.dispatch("deal_created", deal=deal, actor=actor)
    return deal


def create_deal_from_lead(lead, *, account: Account, contact: Contact | None, actor: User,
                           pipeline: Pipeline | None = None, name: str | None = None,
                           amount: Decimal | None = None) -> Deal:
    return create_deal(
        name=name or f"{account.name} Deal",
        account=account,
        contact=contact,
        actor=actor,
        pipeline=pipeline,
        amount=amount or Decimal("0"),
    )


def move_deal_stage(deal: Deal, new_stage: PipelineStage, actor: User, notes: str = "") -> None:
    with transaction.atomic():
        old_stage = deal.stage
        deal.stage = new_stage
        if new_stage.is_won:
            deal.status = DealStatus.WON
            deal.actual_close_date = timezone.now().date()
        elif new_stage.is_lost:
            deal.status = DealStatus.LOST
        else:
            deal.status = DealStatus.OPEN
        deal.save(update_fields=["stage", "status", "actual_close_date"])
        DealStageHistory.objects.create(
            deal=deal, from_stage=old_stage, to_stage=new_stage, changed_by=actor, notes=notes
        )

    events.dispatch("deal_stage_changed", deal=deal, old_stage=old_stage, new_stage=new_stage, actor=actor)
    if new_stage.is_won:
        events.dispatch("deal_won", deal=deal, actor=actor)
    elif new_stage.is_lost:
        events.dispatch("deal_lost", deal=deal, actor=actor)
