from django.db import transaction

from apps.accounts_contacts.models import Account, Contact
from apps.users.models import User


def create_account(*, name: str, actor: User, **fields) -> Account:
    return Account.objects.create(name=name, owner=actor, created_by=actor, **fields)


def create_contact(*, first_name: str, last_name: str, actor: User, account: Account | None = None, **fields) -> Contact:
    contact = Contact.objects.create(
        first_name=first_name,
        last_name=last_name,
        account=account,
        owner=actor,
        created_by=actor,
        **fields,
    )
    if contact.is_primary and account is not None:
        set_primary_contact(contact, actor=actor)
    return contact


def set_primary_contact(contact: Contact, *, actor: User) -> None:
    """Enforces "exactly one primary contact per account" at the service
    layer rather than a DB constraint, per the plan's simplicity trade-off."""
    if contact.account_id is None:
        raise ValueError("Cannot set a primary contact with no account.")

    with transaction.atomic():
        Contact.objects.filter(account=contact.account, is_primary=True).exclude(pk=contact.pk).update(
            is_primary=False
        )
        contact.is_primary = True
        contact.save(update_fields=["is_primary"])
