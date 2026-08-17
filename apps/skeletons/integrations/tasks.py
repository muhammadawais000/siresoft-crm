import logging

import requests
from celery import shared_task

from apps.core.celery_base import TenantAwareTask

logger = logging.getLogger(__name__)


@shared_task(base=TenantAwareTask)
def deliver_webhook_task(schema_name: str, endpoint_id: int, event_name: str, payload: dict):
    from apps.skeletons.integrations.models import WebhookDeliveryLog, WebhookEndpoint

    endpoint = WebhookEndpoint.objects.get(pk=endpoint_id)
    headers = {"Content-Type": "application/json"}
    if endpoint.secret:
        headers["X-Webhook-Secret"] = endpoint.secret

    body = {"event": event_name, "data": payload}
    try:
        response = requests.post(endpoint.target_url, json=body, headers=headers, timeout=10)
        WebhookDeliveryLog.objects.create(
            endpoint=endpoint, event_name=event_name, payload=payload,
            response_status=response.status_code, success=response.ok,
        )
    except requests.RequestException as exc:
        logger.warning("Webhook delivery failed for endpoint %s: %s", endpoint_id, exc)
        WebhookDeliveryLog.objects.create(
            endpoint=endpoint, event_name=event_name, payload=payload,
            success=False, error=str(exc)[:500],
        )
