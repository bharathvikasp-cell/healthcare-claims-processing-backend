from __future__ import annotations
from decimal import Decimal
from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.core.cache import cache
from app.core.metrics import CLAIMS_PROCESSED, EXCEPTION_QUEUE_DEPTH
from app.models.provider import Provider
from app.models.member import Member
from app.models.claim import Claim, ClaimLine, Appeal
from app.models.payment import ClaimPayment
from app.models.exception import ClaimException
from app.repositories.claims import ProviderRepository, MemberRepository, ClaimRepository, WorkflowRepository
from app.schemas.claim import ClaimCreate, AppealCreate
from app.schemas.member import MemberCreate
from app.schemas.provider import ProviderCreate
from app.services.claim_rules import validate_claim, requires_prior_auth

class ProviderService:
    def __init__(self, db: Session): self.repo = ProviderRepository(db)
    def create(self, payload: ProviderCreate): return self.repo.create(Provider(**payload.model_dump()))
    def list(self, limit: int, offset: int, network_status: str | None): return self.repo.list(limit, offset, network_status)

class MemberService:
    def __init__(self, db: Session): self.repo = MemberRepository(db)
    def create(self, payload: MemberCreate): return self.repo.create(Member(**payload.model_dump()))
    def list(self, limit: int, offset: int, coverage_active: bool | None): return self.repo.list(limit, offset, coverage_active)

class ClaimService:
    def __init__(self, db: Session):
        self.db = db
        self.providers = ProviderRepository(db)
        self.members = MemberRepository(db)
        self.claims = ClaimRepository(db)
        self.workflow = WorkflowRepository(db)

    def intake(self, payload: ClaimCreate, actor_user_id: str | None = None) -> Claim:
        provider = self.providers.get(payload.provider_id)
        member = self.members.get(payload.member_id)
        if not provider or not member:
            raise HTTPException(status_code=404, detail="Provider or member not found")
        errors = validate_claim(payload, member, provider)
        claim = Claim(
            claim_number=f"CLM-{uuid4().hex[:10].upper()}", provider_id=payload.provider_id, member_id=payload.member_id,
            service_date=payload.service_date, diagnosis_code=payload.diagnosis_code, procedure_code=payload.procedure_code,
            billed_amount=payload.billed_amount, prior_auth_required=requires_prior_auth(payload.procedure_code),
            prior_auth_number=payload.prior_auth_number, status="received",
        )
        lines = [ClaimLine(claim=claim, **line.model_dump()) for line in payload.lines]
        claim = self.claims.create(claim, lines)
        self.workflow.audit(actor_user_id, "claim_intake", "claim", claim.id, f"Claim {claim.claim_number} received")
        if errors:
            code, reason = errors[0]
            claim.status = "denied"
            claim.denial_code = code
            claim.denial_reason = reason
            for err_code, err_reason in errors:
                self.workflow.exception(claim.id, err_code, err_reason)
            self.db.commit(); self.db.refresh(claim)
            CLAIMS_PROCESSED.labels(outcome="validation_denied").inc()
        elif claim.prior_auth_required:
            claim.status = "pending_prior_auth"
            self.db.commit(); self.db.refresh(claim)
        cache.set_json(f"claim:{claim.id}", {"id": claim.id, "status": claim.status}, ttl=120)
        return claim

    def adjudicate(self, claim_id: str, actor_user_id: str | None = None) -> Claim:
        claim = self.claims.get(claim_id)
        if not claim: raise HTTPException(status_code=404, detail="Claim not found")
        if claim.status == "denied": return claim
        claim.status = "in_adjudication"
        if claim.prior_auth_required and not claim.prior_auth_number:
            claim.status = "denied"; claim.denial_code = "PRIOR_AUTH_REQUIRED"; claim.denial_reason = "Procedure requires prior authorization."
            self.workflow.exception(claim.id, "PRIOR_AUTH_REQUIRED", claim.denial_reason)
            CLAIMS_PROCESSED.labels(outcome="denied").inc()
        else:
            allowed_rate = Decimal("0.80") if claim.provider and claim.provider.network_status == "in_network" else Decimal("0.55")
            claim.allowed_amount = (claim.billed_amount * allowed_rate).quantize(Decimal("0.01"))
            claim.status = "approved"
            CLAIMS_PROCESSED.labels(outcome="approved").inc()
        claim.version += 1
        self.db.commit(); self.db.refresh(claim)
        self.workflow.audit(actor_user_id, "claim_adjudicated", "claim", claim.id, f"Claim moved to {claim.status}")
        self._refresh_exception_metric()
        return claim

    def pay(self, claim_id: str, actor_user_id: str | None = None) -> ClaimPayment:
        claim = self.claims.get(claim_id)
        if not claim: raise HTTPException(status_code=404, detail="Claim not found")
        if claim.status != "approved": raise HTTPException(status_code=409, detail="Only approved claims can be paid")
        payment = ClaimPayment(claim_id=claim.id, payment_reference=f"PAY-{uuid4().hex[:12].upper()}", amount=claim.allowed_amount)
        claim.paid_amount = claim.allowed_amount; claim.status = "paid"; claim.version += 1
        self.db.commit()
        payment = self.workflow.payment(payment)
        self.workflow.audit(actor_user_id, "claim_paid", "claim", claim.id, f"Payment {payment.payment_reference} simulated")
        return payment

    def appeal(self, claim_id: str, payload: AppealCreate, actor_user_id: str | None = None) -> Appeal:
        claim = self.claims.get(claim_id)
        if not claim: raise HTTPException(status_code=404, detail="Claim not found")
        if claim.status not in {"denied", "appealed"}: raise HTTPException(status_code=409, detail="Only denied claims can be appealed")
        claim.status = "appealed"; claim.version += 1
        appeal = Appeal(claim_id=claim.id, **payload.model_dump())
        self.db.commit()
        appeal = self.workflow.appeal(appeal)
        self.workflow.audit(actor_user_id, "appeal_submitted", "claim", claim.id, "Appeal submitted")
        return appeal

    def list_claims(self, limit: int, offset: int, status: str | None, member_id: str | None): return self.claims.list(limit, offset, status, member_id)
    def get(self, claim_id: str):
        claim = self.claims.get(claim_id)
        if not claim: raise HTTPException(status_code=404, detail="Claim not found")
        return claim
    def search(self, q: str, limit: int): return self.claims.search(q, limit)
    def audit_logs(self, limit: int, offset: int, entity_type: str | None): return self.workflow.audit_page(limit, offset, entity_type)
    def exceptions(self, limit: int, offset: int, status: str | None): return self.workflow.exceptions_page(limit, offset, status)
    def summary(self) -> dict:
        rows = self.db.execute(select(Claim.status, func.count(Claim.id), func.coalesce(func.sum(Claim.billed_amount), 0), func.coalesce(func.sum(Claim.paid_amount), 0)).group_by(Claim.status)).all()
        return {"by_status": [{"status": r[0], "count": r[1], "billed_amount": float(r[2]), "paid_amount": float(r[3])} for r in rows]}
    def _refresh_exception_metric(self) -> None:
        open_count = self.db.scalar(select(func.count()).select_from(ClaimException).where(ClaimException.status == "open")) or 0
        EXCEPTION_QUEUE_DEPTH.set(open_count)
