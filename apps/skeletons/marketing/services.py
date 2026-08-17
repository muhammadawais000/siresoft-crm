from apps.leads.models import Lead
from apps.skeletons.marketing.models import Campaign, CampaignMember
from apps.users.models import User


def create_campaign(*, name: str, actor: User, **fields) -> Campaign:
    return Campaign.objects.create(name=name, owner=actor, created_by=actor, **fields)


def add_lead_to_campaign(campaign: Campaign, lead: Lead) -> CampaignMember:
    member, _ = CampaignMember.objects.get_or_create(campaign=campaign, lead=lead)
    return member


def mark_member_status(member: CampaignMember, status: str) -> None:
    member.status = status
    member.save(update_fields=["status"])
