import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')



app = Celery('ecommerce')
app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()

app.conf.beat_schedule = {
    'daily-sales-report': {
        'task': 'store.tasks.run_daily_report',
        'schedule': crontab(hour=0, minute=0),  # midnight
    },
}
