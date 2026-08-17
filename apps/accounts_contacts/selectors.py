from apps.accounts_contacts.models import Account, Contact
from apps.rbac.scoping import scope_to_owner_unless_privileged
from apps.users.models import User


def get_accounts_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(Account.objects.all(), user)
    return qs.filter(**filters) if filters else qs


def get_contacts_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(Contact.objects.select_related("account"), user)
    return qs.filter(**filters) if filters else qs
