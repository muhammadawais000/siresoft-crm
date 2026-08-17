from django.db import connection

from apps.core import events
from apps.deals.tasks import notify_deal_stage_changed_task


@events.on("deal_stage_changed")
def _notify_stage_change(deal, old_stage, new_stage, actor, **_):
    notify_deal_stage_changed_task.delay(
        schema_name=connection.schema_name,
        deal_id=deal.id,
        old_stage_id=old_stage.id if old_stage else None,
        new_stage_id=new_stage.id,
    )
