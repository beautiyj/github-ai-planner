#!/bin/sh
set -e

mkdir -p /app/data /app/staticfiles
python manage.py migrate --noinput
python manage.py collectstatic --noinput --clear

GUNICORN_WORKERS=${GUNICORN_WORKERS:-2}
exec gunicorn config.wsgi:application \
  --bind 0.0.0.0:8000 \
  --workers "$GUNICORN_WORKERS" \
  --timeout 60 \
  --access-logfile - \
  --error-logfile -
