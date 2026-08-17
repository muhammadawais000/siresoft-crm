import celery
from django_tenants.utils import schema_context


class TenantAwareTask(celery.Task):
    """Base class for every tenant-scoped Celery task.

    A Celery worker process has no HTTP request, so nothing sets the
    Postgres search_path for it. Messages cross a process boundary via
    Redis and carry no ambient state, so `schema_name` must be passed
    explicitly by the caller (never inferred) as the first argument to
    every tenant-scoped task:

        score_lead_task.delay(schema_name=connection.schema_name, lead_id=lead.id)

    IMPORTANT: `schema_name` must be a real, declared parameter on the
    task function itself (e.g. `def score_lead_task(schema_name, lead_id)`),
    not just something `__call__` injects. Celery's `apply_async` validates
    `.delay()`/`.apply_async()` kwargs against the wrapped function's own
    signature *before* `__call__` ever runs — an undeclared `schema_name`
    kwarg fails that static check immediately, before entering this class
    at all. `__call__` wraps the whole invocation in that tenant's
    schema_context before `run()` executes, so the task body's ORM
    queries land in the right schema; the task function receives
    `schema_name` too (usually unused beyond that) purely so the
    signature check passes.
    """

    abstract = True

    def __call__(self, schema_name: str, *args, **kwargs):
        with schema_context(schema_name):
            return self.run(schema_name, *args, **kwargs)
