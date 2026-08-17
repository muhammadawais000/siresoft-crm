from apps.core.exceptions import DomainError
from apps.skeletons.communication_hub.models import CommunicationLog
from apps.users.models import User


class InvalidAttachment(DomainError):
    pass


def _validate_single_attachment(*, lead=None, contact=None, account=None, deal=None) -> None:
    attached = [lead, contact, account, deal]
    if sum(1 for a in attached if a is not None) != 1:
        raise InvalidAttachment("Exactly one of lead/contact/account/deal must be set.")


def log_communication(*, direction: str, channel: str, actor: User, lead=None, contact=None,
                       account=None, deal=None, **fields) -> CommunicationLog:
    _validate_single_attachment(lead=lead, contact=contact, account=account, deal=deal)
    return CommunicationLog.objects.create(
        direction=direction, channel=channel, logged_by=actor,
        lead=lead, contact=contact, account=account, deal=deal, **fields,
    )
