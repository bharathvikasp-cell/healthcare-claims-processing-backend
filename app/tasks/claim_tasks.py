from __future__ import annotations
from app.db.session import SessionLocal
from app.services.claim_service import ClaimService
from app.core.metrics import CELERY_TASKS
from app.tasks.celery_app import celery_app

@celery_app.task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_jitter=True, retry_kwargs={"max_retries": 3})
def process_claim_async(self, claim_id: str, actor_user_id: str | None = None):
    db = SessionLocal()
    try:
        claim = ClaimService(db).adjudicate(claim_id, actor_user_id)
        CELERY_TASKS.labels(task="process_claim_async", status="success").inc()
        return {"claim_id": claim.id, "status": claim.status}
    except Exception:
        CELERY_TASKS.labels(task="process_claim_async", status="failure").inc()
        raise
    finally:
        db.close()
