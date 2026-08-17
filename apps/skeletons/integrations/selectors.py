from apps.skeletons.integrations.models import WebhookEndpoint


def get_all_webhooks(**filters):
    qs = WebhookEndpoint.objects.all()
    return qs.filter(**filters) if filters else qs
