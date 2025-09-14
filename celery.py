import os
from celery import Celery
from celery.schedules import crontab

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_clone.settings')

app = Celery('youtube_clone')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
# - namespace='CELERY' means all celery-related configuration keys
#   should have a `CELERY_` prefix.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Celery Beat Schedule
app.conf.beat_schedule = {
    'scrape-trending-videos': {
        'task': 'scraping.tasks.scrape_trending_videos_task',
        'schedule': crontab(minute=0, hour='*/2'),  # Every 2 hours
    },
    'cleanup-old-logs': {
        'task': 'scraping.tasks.cleanup_old_scraping_logs',
        'schedule': crontab(minute=0, hour=2),  # Daily at 2 AM
    },
    'health-check-scraping': {
        'task': 'scraping.tasks.health_check_scraping',
        'schedule': crontab(minute='*/30'),  # Every 30 minutes
    },
}

app.conf.timezone = 'UTC'

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')