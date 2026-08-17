from apps.skeletons.integrations.models import WebhookEndpoint
from apps.users.models import User


def create_webhook(*, name: str, target_url: str, event_name: str, actor: User, **fields) -> WebhookEndpoint:
    return WebhookEndpoint.objects.create(
        name=name, target_url=target_url, event_name=event_name, created_by=actor, **fields
    )


def toggle_webhook(endpoint: WebhookEndpoint) -> None:
    endpoint.is_active = not endpoint.is_active
    endpoint.save(update_fields=["is_active"])
