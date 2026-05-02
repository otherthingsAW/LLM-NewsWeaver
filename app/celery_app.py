from celery import Celery
from celery.schedules import crontab
from celery.signals import task_prerun, task_postrun
from flask import Flask
from app.config import Config


def make_celery(app: Flask = None) -> Celery:
    if app is None:
        app = Flask(__name__)
        app.config.from_object(Config)
    
    celery = Celery(
        app.import_name,
        broker=app.config.get('CELERY_BROKER_URL', 'redis://localhost:6379/0'),
        backend=app.config.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
    )
    
    fetch_interval = app.config.get('FEED_FETCH_INTERVAL', 3600)
    
    celery.conf.update(
        task_serializer='json',
        accept_content=['json'],
        result_serializer='json',
        timezone='UTC',
        enable_utc=True,
        task_acks_late=True,
        worker_prefetch_multiplier=1,
        task_track_started=True,
        task_time_limit=300,
        task_soft_time_limit=240,
        imports=[
            'app.tasks.fetch_tasks',
        ],
        beat_schedule={
            'schedule-all-feeds-every-hour': {
                'task': 'app.tasks.fetch_tasks.schedule_all_feeds',
                'schedule': fetch_interval,
                'args': (),
            },
        },
        beat_schedule_filename='celerybeat-schedule',
    )
    
    TaskBase = celery.Task
    
    class ContextTask(TaskBase):
        abstract = True
        
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return TaskBase.__call__(self, *args, **kwargs)
    
    celery.Task = ContextTask
    
    return celery


celery = make_celery()


@task_prerun.connect
def task_prerun_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, **extra):
    pass


@task_postrun.connect
def task_postrun_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, retval=None, state=None, **extra):
    pass