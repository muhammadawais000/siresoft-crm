from apps.core import events
from apps.core.events import KNOWN_EVENTS


def _record(event_name, **payload):
    from apps.skeletons.audit_log.models import AuditLogEntry

    actor = payload.get("actor")
    subject = next((v for k, v in payload.items() if k != "actor" and v is not None), None)
    AuditLogEntry.objects.create(
        actor=actor if actor else None,
        event_name=event_name,
        summary=str(subject) if subject is not None else "",
        payload=events.to_json_safe_payload(payload),
    )


def _make_handler(event_name):
    def handler(**payload):
        _record(event_name, **payload)

    return handler


for _event_name, _label in KNOWN_EVENTS:
    events.on(_event_name)(_make_handler(_event_name))
