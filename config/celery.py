import os

from celery import Celery


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
app = Celery('netmind')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'health-check': {'task': 'monitoring.tasks.health_check', 'schedule': 60.0},
    'configuration-backup': {'task': 'monitoring.tasks.backup_all', 'schedule': 86400.0},
}
