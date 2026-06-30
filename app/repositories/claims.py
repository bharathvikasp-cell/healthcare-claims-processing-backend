from __future__ import annotations
from sqlalchemy import select, or_
from app.models.provider import Provider
from app.models.member import Member
from app.models.claim import Claim, ClaimLine, Appeal
from app.models.audit import AuditLog
from app.models.exception import ClaimException
from app.models.payment import ClaimPayment
from app.repositories.base import Repository

class ProviderRepository(Repository):
    def create(self, provider: Provider) -> Provider:
        self.db.add(provider); self.db.commit(); self.db.refresh(provider); return provider
    def get(self, provider_id: str) -> Provider | None:
        return self.db.get(Provider, provider_id)
    def list(self, limit: int, offset: int, network_status: str | None = None):
        filters = [Provider.network_status == network_status] if network_status else []
        return self.page(Provider, limit, offset, *filters)

class MemberRepository(Repository):
    def create(self, member: Member) -> Member:
        self.db.add(member); self.db.commit(); self.db.refresh(member); return member
    def get(self, member_id: str) -> Member | None:
        return self.db.get(Member, member_id)
    def list(self, limit: int, offset: int, coverage_active: bool | None = None):
        filters = [Member.coverage_active == coverage_active] if coverage_active is not None else []
        return self.page(Member, limit, offset, *filters)

class ClaimRepository(Repository):
    def create(self, claim: Claim, lines: list[ClaimLine]) -> Claim:
        self.db.add(claim)
        for line in lines:
            self.db.add(line)
        self.db.commit(); self.db.refresh(claim); return claim
    def get(self, claim_id: str) -> Claim | None:
        return self.db.get(Claim, claim_id)
    def list(self, limit: int, offset: int, status: str | None = None, member_id: str | None = None):
        filters = []
        if status: filters.append(Claim.status == status)
        if member_id: filters.append(Claim.member_id == member_id)
        return self.page(Claim, limit, offset, *filters)
    def search(self, query: str, limit: int):
        pattern = f"%{query}%"
        return list(self.db.scalars(select(Claim).where(or_(Claim.claim_number.ilike(pattern), Claim.diagnosis_code.ilike(pattern), Claim.procedure_code.ilike(pattern))).limit(limit)))

class WorkflowRepository(Repository):
    def audit(self, actor_user_id: str | None, action: str, entity_type: str, entity_id: str, detail: str) -> AuditLog:
        log = AuditLog(actor_user_id=actor_user_id, action=action, entity_type=entity_type, entity_id=entity_id, detail=detail)
        self.db.add(log); self.db.commit(); self.db.refresh(log); return log
    def exception(self, claim_id: str, reason_code: str, description: str) -> ClaimException:
        row = ClaimException(claim_id=claim_id, reason_code=reason_code, description=description)
        self.db.add(row); self.db.commit(); self.db.refresh(row); return row
    def appeal(self, appeal: Appeal) -> Appeal:
        self.db.add(appeal); self.db.commit(); self.db.refresh(appeal); return appeal
    def payment(self, payment: ClaimPayment) -> ClaimPayment:
        self.db.add(payment); self.db.commit(); self.db.refresh(payment); return payment
    def audit_page(self, limit: int, offset: int, entity_type: str | None = None):
        filters = [AuditLog.entity_type == entity_type] if entity_type else []
        return self.page(AuditLog, limit, offset, *filters)
    def exceptions_page(self, limit: int, offset: int, status: str | None = None):
        filters = [ClaimException.status == status] if status else []
        return self.page(ClaimException, limit, offset, *filters)
