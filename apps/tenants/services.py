from django_tenants.utils import schema_context

from apps.tenants.models import Client, Domain


def provision_tenant(*, name: str, schema_name: str, domain_url: str, is_primary: bool = True) -> Client:
    """Creates a new tenant: Client row (triggers schema creation + migration
    via django-tenants' auto_create_schema), a Domain pointing at it, and
    seeds the default RBAC groups inside the new schema."""
    client = Client.objects.create(name=name, schema_name=schema_name)
    Domain.objects.create(domain=domain_url, tenant=client, is_primary=is_primary)

    with schema_context(schema_name):
        from apps.rbac.services import seed_default_roles

        seed_default_roles()

    return client


def deprovision_tenant(client: Client) -> None:
    client.is_active = False
    client.save(update_fields=["is_active"])
