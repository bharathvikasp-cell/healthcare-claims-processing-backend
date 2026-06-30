from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.db.session import get_db

router = APIRouter()

@router.get("/health", summary="Service liveness check")
def health():
    return {"status": "ok", "service": "healthcare-claims-processing-backend"}

@router.get("/ready", summary="Readiness check with database probe")
def ready(db: Session = Depends(get_db)):
    db.execute(text("select 1"))
    return {"status": "ready", "database": "ok"}
