from django.utils import timezone

from apps.core import events
from apps.skeletons.ticketing.models import Ticket, TicketComment, TicketStatus
from apps.users.models import User


def create_ticket(*, subject: str, actor: User, assigned_to: User, **fields) -> Ticket:
    ticket = Ticket.objects.create(
        subject=subject, owner=actor, created_by=actor, assigned_to=assigned_to, **fields
    )
    events.dispatch("ticket_created", ticket=ticket, actor=actor)
    return ticket


def add_comment(ticket: Ticket, *, author: User, body: str) -> TicketComment:
    return TicketComment.objects.create(ticket=ticket, author=author, body=body)


def resolve_ticket(ticket: Ticket, actor: User) -> None:
    ticket.status = TicketStatus.RESOLVED
    ticket.resolved_at = timezone.now()
    ticket.save(update_fields=["status", "resolved_at"])
    events.dispatch("ticket_resolved", ticket=ticket, actor=actor)


def close_ticket(ticket: Ticket, actor: User) -> None:
    ticket.status = TicketStatus.CLOSED
    ticket.save(update_fields=["status"])
