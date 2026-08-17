from apps.core import events
from apps.core.events import KNOWN_EVENTS


def _run_matching_rules(event_name, **payload):
    from apps.skeletons.workflow_engine.models import WorkflowRule
    from apps.skeletons.workflow_engine.services import execute_rule

    for rule in WorkflowRule.objects.filter(trigger_event=event_name, is_active=True):
        execute_rule(rule, payload)


def _make_handler(event_name):
    def handler(**payload):
        _run_matching_rules(event_name, **payload)

    return handler


# One handler registered per known event name — this is what makes
# WorkflowRule tenant-configurable at the DB level instead of requiring a
# code change per rule: any app's `events.dispatch(name, ...)` call already
# wired in leads/deals/ticketing is automatically a potential trigger.
for _event_name, _label in KNOWN_EVENTS:
    events.on(_event_name)(_make_handler(_event_name))
