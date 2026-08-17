"""Lightweight in-process domain event dispatcher.

Deliberately not raw Django signals (post_save etc.) — those couple too
tightly to ORM saves and fire during things like data imports/migrations
where no "business event" actually happened. Instead, `services.py`
functions call `dispatch(...)` at the exact moment a business event occurs.

This dispatcher is the seed of the future Workflow Engine module: that
module will replace the hardcoded `@on(...)` handlers registered in each
app's signals.py with tenant-configurable, DB-stored trigger/condition/
action rules — but will reuse these exact same `dispatch()` call sites, so
no rework is needed in the core modules when it ships.
"""

from collections import defaultdict
from typing import Callable

# Single source of truth for event names any module can trigger on —
# Automation (workflow rules), Audit Log, and Integrations (webhooks) all
# let a tenant pick from this list rather than each hardcoding its own copy.
KNOWN_EVENTS = [
    ("lead_created", "Lead created"),
    ("lead_assigned", "Lead assigned"),
    ("lead_converted", "Lead converted"),
    ("deal_created", "Deal created"),
    ("deal_stage_changed", "Deal stage changed"),
    ("deal_won", "Deal won"),
    ("deal_lost", "Deal lost"),
    ("task_completed", "Task completed"),
    ("ticket_created", "Ticket created"),
    ("ticket_resolved", "Ticket resolved"),
]

_registry: dict[str, list[Callable]] = defaultdict(list)


def on(event_name: str):
    """Decorator: registers `fn` as a handler for `event_name`."""

    def decorator(fn: Callable) -> Callable:
        _registry[event_name].append(fn)
        return fn

    return decorator


def dispatch(event_name: str, **payload) -> None:
    """Synchronous, in-process. Handlers that need async work (sending an
    email, calling an external API) call `.delay()` on a Celery task
    themselves — dispatch() does not do that on their behalf."""
    for handler in _registry[event_name]:
        handler(**payload)


def to_json_safe_payload(payload: dict) -> dict:
    """Converts a dispatch() payload (which holds live model instances) into
    a JSON-serializable summary — used by Audit Log (stored in a JSONField)
    and Integrations (sent as an outbound webhook body), so neither needs
    its own model-introspection logic."""
    from django.db.models import Model

    safe = {}
    for key, value in payload.items():
        if isinstance(value, Model):
            safe[key] = {"model": value._meta.label_lower, "pk": value.pk, "repr": str(value)}
        elif isinstance(value, (str, int, float, bool)) or value is None:
            safe[key] = value
        else:
            safe[key] = str(value)
    return safe
