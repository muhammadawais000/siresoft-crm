from django.db import connection

from apps.core import events
from apps.leads.tasks import notify_lead_assigned_task, score_lead_task


@events.on("lead_created")
def _score_on_create(lead, actor, **_):
    score_lead_task.delay(schema_name=connection.schema_name, lead_id=lead.id)


@events.on("lead_assigned")
def _notify_on_assignment(lead, assignee, actor, **_):
    notify_lead_assigned_task.delay(
        schema_name=connection.schema_name, lead_id=lead.id, assignee_id=assignee.id
    )
