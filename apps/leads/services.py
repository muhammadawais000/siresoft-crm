from dataclasses import dataclass
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.accounts_contacts.models import Account, Contact
from apps.accounts_contacts.services import create_account, create_contact
from apps.core import events
from apps.core.exceptions import DomainError
from apps.deals.models import Deal, Pipeline
from apps.deals.services import create_deal_from_lead
from apps.leads.models import Lead, LeadStatus
from apps.users.models import User


class LeadAlreadyConverted(DomainError):
    pass


@dataclass
class ConversionResult:
    account: Account
    contact: Contact
    deal: Deal | None


def _find_or_create_account(lead: Lead, actor: User) -> Account:
    if lead.company_name:
        existing = Account.objects.filter(name__iexact=lead.company_name).first()
        if existing:
            return existing
        return create_account(name=lead.company_name, actor=actor)
    return create_account(name=lead.full_name or lead.email, actor=actor)


def _create_contact_from_lead(lead: Lead, account: Account, actor: User) -> Contact:
    return create_contact(
        first_name=lead.first_name,
        last_name=lead.last_name,
        actor=actor,
        account=account,
        email=lead.email,
        phone=lead.phone,
        title=lead.job_title,
    )


def convert_lead(
    lead: Lead,
    actor: User,
    *,
    create_deal: bool = True,
    deal_name: str | None = None,
    deal_amount: Decimal | None = None,
    pipeline: Pipeline | None = None,
) -> ConversionResult:
    """Atomic: finds/creates an Account+Contact, optionally creates a Deal,
    marks the Lead converted, and dispatches `lead_converted`. This is the
    reference services-layer implementation every other app's mutating
    logic should mirror (plain function, explicit args, one transaction)."""
    if lead.converted_at is not None:
        raise LeadAlreadyConverted(f"Lead {lead.id} was already converted at {lead.converted_at}.")

    with transaction.atomic():
        account = _find_or_create_account(lead, actor)
        contact = _create_contact_from_lead(lead, account, actor)
        deal = None
        if create_deal:
            deal = create_deal_from_lead(
                lead, account=account, contact=contact, actor=actor,
                pipeline=pipeline, name=deal_name, amount=deal_amount,
            )

        lead.status = LeadStatus.CONVERTED
        lead.converted_at = timezone.now()
        lead.converted_account = account
        lead.converted_contact = contact
        lead.converted_deal = deal
        lead.save(update_fields=[
            "status", "converted_at", "converted_account", "converted_contact", "converted_deal",
        ])

    events.dispatch("lead_converted", lead=lead, account=account, contact=contact, deal=deal, actor=actor)
    return ConversionResult(account=account, contact=contact, deal=deal)


def create_lead(*, actor: User, **fields) -> Lead:
    lead = Lead.objects.create(owner=actor, created_by=actor, **fields)
    events.dispatch("lead_created", lead=lead, actor=actor)
    return lead


def recalculate_score(lead: Lead) -> int:
    """Simple, transparent starting model — deliberately not a black box.
    Phase 2 Marketing Automation module can layer richer signals on top."""
    score = 0
    if lead.email:
        score += 20
    if lead.phone:
        score += 10
    if lead.company_name:
        score += 20
    if lead.job_title:
        score += 10
    if lead.source == "referral":
        score += 30
    elif lead.source == "web":
        score += 10
    if lead.status == LeadStatus.CONTACTED:
        score += 10
    elif lead.status == LeadStatus.QUALIFIED:
        score += 30
    return min(score, 100)


def assign_owner(lead: Lead, new_owner: User, actor: User) -> None:
    lead.owner = new_owner
    lead.assigned_at = timezone.now()
    lead.save(update_fields=["owner", "assigned_at"])
    events.dispatch("lead_assigned", lead=lead, assignee=new_owner, actor=actor)
