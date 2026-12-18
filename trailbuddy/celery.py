import os

from celery import Celery
from celery.schedules import crontab
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'trailbuddy.settings')

celery_app = Celery('trailbuddy')

celery_app.config_from_object('django.conf:settings', namespace='CELERY')

celery_app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)

# Scheduled (periodic) tasks - started with "celery -A trailbuddy beat"
celery_app.conf.beat_schedule = {
    'send-hike-reminders-every-morning': {
        'task': 'trailbuddy.hikes.tasks.send_hike_reminders',
        'schedule': crontab(hour=8, minute=0),
    },
    'close-finished-hikes-every-hour': {
        'task': 'trailbuddy.hikes.tasks.close_finished_hikes',
        'schedule': crontab(minute=0),
    },
}
