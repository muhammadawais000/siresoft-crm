from apps.rbac.scoping import scope_to_owner_unless_privileged
from apps.skeletons.documents.models import Document
from apps.users.models import User


def get_documents_for_user(user: User, **filters):
    qs = scope_to_owner_unless_privileged(Document.objects.all(), user, owner_field="uploaded_by")
    return qs.filter(**filters) if filters else qs
