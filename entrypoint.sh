#!/bin/bash
set -e

export DJANGO_SETTINGS_MODULE=config.settings

echo "==> Running migrations..."
python manage.py migrate --noinput

echo "==> Collecting static files..."
python manage.py collectstatic --noinput

echo "==> Seeding demo data..."
python manage.py seed_lines || true
python manage.py seed_sales_distribution || true

echo "==> Ensuring demo admin user..."
python manage.py shell <<'PY'
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@king.local', 'admin123')
    print('Created admin / admin123')
else:
    print('Admin user already exists')
PY

PORT="${PORT:-7860}"
echo "==> Starting Gunicorn on 0.0.0.0:${PORT}"
exec gunicorn config.wsgi:application \
  --bind "0.0.0.0:${PORT}" \
  --workers 2 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
