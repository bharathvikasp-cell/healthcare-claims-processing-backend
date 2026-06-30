from __future__ import annotations
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.dependencies import require_roles
from app.db.session import get_db
from app.schemas.common import Page
from app.schemas.member import MemberCreate, MemberRead
from app.services.claim_service import MemberService

router = APIRouter(dependencies=[Depends(require_roles("admin", "claims_processor", "auditor", "viewer"))])

@router.post("", response_model=MemberRead, status_code=201, summary="Create member coverage record")
def create_member(payload: MemberCreate, db: Session = Depends(get_db), user=Depends(require_roles("admin", "claims_processor"))):
    return MemberService(db).create(payload)

@router.get("", response_model=Page[MemberRead], summary="List members with coverage filter")
def list_members(limit: int = Query(20, le=100), offset: int = 0, coverage_active: bool | None = None, db: Session = Depends(get_db)):
    items, total = MemberService(db).list(limit, offset, coverage_active)
    return {"items": items, "total": total, "limit": limit, "offset": offset}
