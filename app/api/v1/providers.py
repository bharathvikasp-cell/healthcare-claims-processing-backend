from __future__ import annotations
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.dependencies import require_roles
from app.db.session import get_db
from app.schemas.common import Page
from app.schemas.provider import ProviderCreate, ProviderRead
from app.services.claim_service import ProviderService

router = APIRouter(dependencies=[Depends(require_roles("admin", "claims_processor", "auditor", "viewer"))])

@router.post("", response_model=ProviderRead, status_code=201, summary="Register provider")
def create_provider(payload: ProviderCreate, db: Session = Depends(get_db), user=Depends(require_roles("admin", "claims_processor"))):
    return ProviderService(db).create(payload)

@router.get("", response_model=Page[ProviderRead], summary="List providers with network filter")
def list_providers(limit: int = Query(20, le=100), offset: int = 0, network_status: str | None = None, db: Session = Depends(get_db)):
    items, total = ProviderService(db).list(limit, offset, network_status)
    return {"items": items, "total": total, "limit": limit, "offset": offset}
