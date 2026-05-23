from celery import Celery

def make_celery():
    celery = Celery(
        'task_queue',
        broker='redis://localhost:6379/0',
        backend='redis://localhost:6379/0'
    )
    
    celery.conf.update(
        task_serializer='json',
        accept_content=['json'],
        result_serializer='json',
        timezone='Asia/Shanghai',
        enable_utc=True,
        task_track_started=True,
        task_time_limit=3600,
        worker_prefetch_multiplier=1,
        worker_max_tasks_per_child=1000,
    )
    
    return celery

celery = make_celery()
