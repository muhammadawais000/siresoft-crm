from apps.skeletons.workflow_engine.models import WorkflowRule


def get_all_rules(**filters):
    qs = WorkflowRule.objects.all()
    return qs.filter(**filters) if filters else qs
