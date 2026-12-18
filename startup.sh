#!/bin/bash
# Startup command for Azure App Service (Linux, Python 3.11)
python manage.py migrate --noinput
python manage.py create_groups
python manage.py collectstatic --noinput
gunicorn trailbuddy.wsgi:application --workers=3 --timeout 600 --bind=0.0.0.0:8000
