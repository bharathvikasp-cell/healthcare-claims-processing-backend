from __future__ import annotations
from fastapi import APIRouter, Depends, Query, BackgroundTasks
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user, require_roles
from app.db.session import get_db
from app.schemas.common import Page
from app.schemas.claim import ClaimCreate, ClaimRead, AppealCreate, AppealRead, PaymentRead, ExceptionRead
from app.schemas.audit import AuditLogRead
from app.services.claim_service import ClaimService
from app.tasks.claim_tasks import process_claim_async

router = APIRouter(dependencies=[Depends(require_roles("admin", "claims_processor", "auditor", "viewer"))])

@router.post("", response_model=ClaimRead, status_code=201, summary="Submit claim intake", description="Receives a healthcare claim, validates member/provider eligibility, prior authorization, and routes exceptions.")
def submit_claim(payload: ClaimCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db), user=Depends(require_roles("admin", "claims_processor"))):
    claim = ClaimService(db).intake(payload, user.id)
    if claim.status in {"received", "pending_prior_auth"}:
        background_tasks.add_task(lambda: None)
    return claim

@router.get("", response_model=Page[ClaimRead], summary="List claims with filters")
def list_claims(limit: int = Query(20, le=100), offset: int = 0, status: str | None = None, member_id: str | None = None, db: Session = Depends(get_db)):
    items, total = ClaimService(db).list_claims(limit, offset, status, member_id)
    return {"items": items, "total": total, "limit": limit, "offset": offset}

@router.get("/summary", summary="Claims operational dashboard summary")
def summary(db: Session = Depends(get_db)):
    return ClaimService(db).summary()

@router.get("/search", response_model=list[ClaimRead], summary="Search claims")
def search_claims(q: str, limit: int = Query(10, le=50), db: Session = Depends(get_db)):
    return ClaimService(db).search(q, limit)

@router.get("/exceptions", response_model=Page[ExceptionRead], summary="Exception queue")
def exception_queue(limit: int = Query(20, le=100), offset: int = 0, status: str | None = "open", db: Session = Depends(get_db), user=Depends(require_roles("admin", "claims_processor", "auditor"))):
    items, total = ClaimService(db).exceptions(limit, offset, status)
    return {"items": items, "total": total, "limit": limit, "offset": offset}

@router.get("/audit-logs", response_model=Page[AuditLogRead], summary="Audit trail search")
def audit_logs(limit: int = Query(20, le=100), offset: int = 0, entity_type: str | None = None, db: Session = Depends(get_db), user=Depends(require_roles("admin", "auditor"))):
    items, total = ClaimService(db).audit_logs(limit, offset, entity_type)
    return {"items": items, "total": total, "limit": limit, "offset": offset}

@router.get("/{claim_id}", response_model=ClaimRead, summary="Get claim detail")
def get_claim(claim_id: str, db: Session = Depends(get_db)):
    return ClaimService(db).get(claim_id)

@router.post("/{claim_id}/adjudicate", response_model=ClaimRead, summary="Run adjudication simulation")
def adjudicate(claim_id: str, db: Session = Depends(get_db), user=Depends(require_roles("admin", "claims_processor"))):
    return ClaimService(db).adjudicate(claim_id, user.id)

@router.post("/{claim_id}/process-job", summary="Queue claim adjudication in Celery")
def queue_processing(claim_id: str, user=Depends(require_roles("admin", "claims_processor"))):
    task = process_claim_async.delay(claim_id, user.id)
    return {"task_id": task.id, "claim_id": claim_id, "status": "queued"}

@router.post("/{claim_id}/payments", response_model=PaymentRead, status_code=201, summary="Simulate claim payment")
def pay_claim(claim_id: str, db: Session = Depends(get_db), user=Depends(require_roles("admin", "claims_processor"))):
    return ClaimService(db).pay(claim_id, user.id)

@router.post("/{claim_id}/appeals", response_model=AppealRead, status_code=201, summary="Submit appeal for denied claim")
def submit_appeal(claim_id: str, payload: AppealCreate, db: Session = Depends(get_db), user=Depends(require_roles("admin", "claims_processor"))):
    return ClaimService(db).appeal(claim_id, payload, user.id)
