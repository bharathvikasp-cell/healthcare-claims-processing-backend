from celery import Celery
from app.core.config import settings

celery_app = Celery("claims", broker=settings.celery_broker_url, backend=settings.celery_result_backend)
celery_app.conf.task_routes = {"app.tasks.claim_tasks.*": {"queue": "claims-processing"}}
celery_app.conf.task_acks_late = True
celery_app.conf.worker_prefetch_multiplier = 1
