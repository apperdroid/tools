from celery import Celery

from app.core.config import settings

celery = Celery("ossf", broker=settings.redis_url, backend=settings.redis_url)
celery.conf.update(task_serializer="json", result_serializer="json", accept_content=["json"],
                   timezone="UTC", enable_utc=True, task_track_started=True,
                   task_acks_late=True, worker_prefetch_multiplier=1)

@celery.task(name="ossf.health")
def health_task() -> dict:
    return {"status": "ok"}