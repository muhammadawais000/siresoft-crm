#!/bin/sh
set -e

# Only the service marked RUN_MIGRATIONS=true (the `web` service in
# docker-compose.yml) does this — celery_worker/celery_beat wait for web
# to report healthy before they start, so migrations only ever run once
# instead of three containers racing to apply the same migration.
if [ "$RUN_MIGRATIONS" = "true" ]; then
  echo "==> Migrating public schema..."
  python manage.py migrate_schemas --shared

  echo "==> Migrating tenant schemas..."
  python manage.py migrate_schemas

  echo "==> Collecting static files..."
  python manage.py collectstatic --noinput
fi

exec "$@"
