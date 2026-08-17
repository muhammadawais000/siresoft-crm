from django.urls import reverse

from apps.core import events
from apps.skeletons.notifications.services import notify


@events.on("lead_assigned")
def _notify_lead_assignee(lead, assignee, actor, **_):
    if assignee != actor:
        notify(
            assignee, verb="Lead assigned to you", description=str(lead),
            url=reverse("webui:lead_detail", args=[lead.pk]),
        )


@events.on("deal_won")
def _notify_deal_won(deal, actor, **_):
    notify(deal.owner, verb="Deal won", description=str(deal), url=reverse("webui:deal_detail", args=[deal.pk]))


@events.on("deal_lost")
def _notify_deal_lost(deal, actor, **_):
    notify(deal.owner, verb="Deal lost", description=str(deal), url=reverse("webui:deal_detail", args=[deal.pk]))


@events.on("ticket_created")
def _notify_ticket_assignee(ticket, actor, **_):
    if ticket.assigned_to != actor:
        notify(
            ticket.assigned_to, verb="Ticket assigned to you", description=ticket.subject,
            url=reverse("webui:ticket_detail", args=[ticket.pk]),
        )
