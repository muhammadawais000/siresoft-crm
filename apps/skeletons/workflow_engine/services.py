from datetime import timedelta

from django.utils import timezone

from apps.skeletons.workflow_engine.models import WorkflowActionType, WorkflowRule, WorkflowRunLog
from apps.users.models import User


def create_rule(*, name: str, trigger_event: str, action_type: str, actor: User, **fields) -> WorkflowRule:
    return WorkflowRule.objects.create(
        name=name, trigger_event=trigger_event, action_type=action_type, created_by=actor, **fields
    )


def toggle_rule(rule: WorkflowRule) -> None:
    rule.is_active = not rule.is_active
    rule.save(update_fields=["is_active"])


def _extract_subject_and_owner(payload: dict):
    """Different events carry different objects — a Deal, a Lead, a
    Ticket — under different payload keys. This picks whichever is
    present and returns (subject, owner) so a single generic action
    (notify/create-task) can work for any trigger_event."""
    for key in ("deal", "lead", "ticket"):
        obj = payload.get(key)
        if obj is not None:
            owner = getattr(obj, "owner", None) or getattr(obj, "assigned_to", None)
            return obj, owner
    return None, None


def execute_rule(rule: WorkflowRule, payload: dict) -> WorkflowRunLog:
    from apps.activities.services import create_task
    from apps.skeletons.notifications.services import notify

    subject, owner = _extract_subject_and_owner(payload)
    success, detail = True, ""

    try:
        if rule.action_type == WorkflowActionType.NOTIFY_OWNER:
            if owner is None:
                raise ValueError("No owner found on the triggering event's payload.")
            notify(owner, verb=rule.name, description=str(subject) if subject else "")

        elif rule.action_type == WorkflowActionType.CREATE_FOLLOWUP_TASK:
            if subject is None or owner is None:
                raise ValueError("No attachable subject/owner found on the triggering event's payload.")
            due_in_days = rule.action_config.get("due_in_days", 1)
            title = rule.action_config.get("title") or rule.name
            kwargs = {"lead": subject} if subject.__class__.__name__ == "Lead" else {"deal": subject}
            create_task(
                title=title, assigned_to=owner, actor=owner,
                due_date=timezone.now().date() + timedelta(days=due_in_days),
                **kwargs,
            )
    except Exception as exc:  # noqa: BLE001 — a misconfigured rule must never break the triggering flow
        success, detail = False, str(exc)[:500]

    return WorkflowRunLog.objects.create(
        rule=rule, event_name=rule.trigger_event, success=success, detail=detail
    )
