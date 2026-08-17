from django.db import connection

from apps.core import events
from apps.core.events import KNOWN_EVENTS, to_json_safe_payload


def _dispatch_webhooks(event_name, **payload):
    from apps.skeletons.integrations.models import WebhookEndpoint
    from apps.skeletons.integrations.tasks import deliver_webhook_task

    safe_payload = to_json_safe_payload(payload)
    for endpoint in WebhookEndpoint.objects.filter(event_name=event_name, is_active=True):
        deliver_webhook_task.delay(
            schema_name=connection.schema_name,
            endpoint_id=endpoint.id,
            event_name=event_name,
            payload=safe_payload,
        )


def _make_handler(event_name):
    def handler(**payload):
        _dispatch_webhooks(event_name, **payload)

    return handler


for _event_name, _label in KNOWN_EVENTS:
    events.on(_event_name)(_make_handler(_event_name))
