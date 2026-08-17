from django.contrib.auth.models import Group, Permission

# (app_label, model_name) for every OWNED model — gets the `owner`-scoped
# treatment: Admin/Manager get full CRUD + view_all, Rep gets add/change/
# view of their own rows, Support gets a read-only baseline.
MANAGED_MODELS = [
    ("leads", "lead"),
    ("accounts_contacts", "account"),
    ("accounts_contacts", "contact"),
    ("deals", "deal"),
    ("deals", "pipeline"),
    ("deals", "pipelinestage"),
    ("activities", "task"),
    ("activities", "note"),
    ("activities", "activity"),
    ("ticketing", "ticket"),
    ("marketing", "campaign"),
    ("catalog_billing", "quote"),
    ("reporting", "savedreport"),
    ("communication_hub", "communicationlog"),
    ("documents", "document"),
]

# (app_label, model_name) for shared, non-owned "tenant configuration"
# models — no per-row ownership, so no view_all distinction; Admin/Manager
# manage them, everyone else (if granted at all) only views.
CONFIG_MODELS = [
    ("catalog_billing", "product"),
    ("workflow_engine", "workflowrule"),
    ("integrations", "webhookendpoint"),
    ("audit_log", "auditlogentry"),
]


def _perms(app_label: str, model_name: str, codenames: list[str]) -> list[Permission]:
    full_codenames = [f"{codename}_{model_name}" for codename in codenames]
    return list(
        Permission.objects.filter(content_type__app_label=app_label, codename__in=full_codenames)
    )


def seed_default_roles() -> None:
    """Called once per tenant at provisioning time (inside that tenant's
    schema_context), after migrations have run and model permissions exist."""
    admin_group, _ = Group.objects.get_or_create(name="Admin")
    manager_group, _ = Group.objects.get_or_create(name="Sales Manager")
    rep_group, _ = Group.objects.get_or_create(name="Sales Rep")
    support_group, _ = Group.objects.get_or_create(name="Support Agent")

    admin_perms, manager_perms, rep_perms, support_perms = [], [], [], []

    for app_label, model_name in MANAGED_MODELS:
        crud = _perms(app_label, model_name, ["add", "change", "delete", "view"])
        view_all = _perms(app_label, model_name, ["view_all"])
        add_change_view = _perms(app_label, model_name, ["add", "change", "view"])
        view_only = _perms(app_label, model_name, ["view"])

        admin_perms += crud + view_all
        manager_perms += crud + view_all
        rep_perms += add_change_view
        support_perms += view_only

    for app_label, model_name in CONFIG_MODELS:
        crud = _perms(app_label, model_name, ["add", "change", "delete", "view"])
        view_only = _perms(app_label, model_name, ["view"])

        admin_perms += crud
        manager_perms += crud
        rep_perms += view_only
        support_perms += view_only

    # Support Agent's specialty: full ownership-aware access to Ticket,
    # beyond the read-only baseline every role gets above.
    support_perms += _perms("ticketing", "ticket", ["add", "change", "delete", "view", "view_all"])

    admin_group.permissions.set(admin_perms)
    manager_group.permissions.set(manager_perms)
    rep_group.permissions.set(rep_perms)
    support_group.permissions.set(support_perms)
