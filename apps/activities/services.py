from apps.activities.models import Activity, Note, Task, TaskStatus
from apps.core import events
from apps.core.exceptions import DomainError
from apps.users.models import User


class InvalidAttachment(DomainError):
    pass


def _validate_single_attachment(*, lead=None, contact=None, account=None, deal=None) -> None:
    attached = [lead, contact, account, deal]
    if sum(1 for a in attached if a is not None) != 1:
        raise InvalidAttachment("Exactly one of lead/contact/account/deal must be set.")


def create_task(*, title: str, assigned_to: User, actor: User, lead=None, contact=None,
                 account=None, deal=None, **fields) -> Task:
    _validate_single_attachment(lead=lead, contact=contact, account=account, deal=deal)
    return Task.objects.create(
        title=title, assigned_to=assigned_to, owner=actor,
        lead=lead, contact=contact, account=account, deal=deal, **fields,
    )


def complete_task(task: Task, actor: User) -> None:
    task.status = TaskStatus.COMPLETED
    task.save(update_fields=["status"])
    events.dispatch("task_completed", task=task, actor=actor)


def create_note(*, body: str, actor: User, lead=None, contact=None, account=None, deal=None) -> Note:
    _validate_single_attachment(lead=lead, contact=contact, account=account, deal=deal)
    return Note.objects.create(
        body=body, author=actor, lead=lead, contact=contact, account=account, deal=deal
    )


def create_activity(*, type: str, subject: str, occurred_at, actor: User, lead=None,
                     contact=None, account=None, deal=None, **fields) -> Activity:
    _validate_single_attachment(lead=lead, contact=contact, account=account, deal=deal)
    return Activity.objects.create(
        type=type, subject=subject, occurred_at=occurred_at, owner=actor,
        lead=lead, contact=contact, account=account, deal=deal, **fields,
    )
