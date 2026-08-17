from apps.core.exceptions import DomainError
from apps.skeletons.documents.models import Document
from apps.users.models import User


class InvalidAttachment(DomainError):
    pass


def _validate_single_attachment(*, lead=None, contact=None, account=None, deal=None) -> None:
    attached = [lead, contact, account, deal]
    if sum(1 for a in attached if a is not None) != 1:
        raise InvalidAttachment("Exactly one of lead/contact/account/deal must be set.")


def upload_document(*, name: str, file, actor: User, lead=None, contact=None, account=None,
                     deal=None, **fields) -> Document:
    _validate_single_attachment(lead=lead, contact=contact, account=account, deal=deal)
    return Document.objects.create(
        name=name, file=file, uploaded_by=actor,
        lead=lead, contact=contact, account=account, deal=deal, **fields,
    )
