from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.auth import LoginRequest, TokenResponse, UserCreate, UserRead
from app.services.auth_service import AuthService
from app.api.dependencies import require_roles

router = APIRouter()

@router.post("/login", response_model=TokenResponse, summary="Authenticate user and issue JWT")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    return AuthService(db).login(payload.email, payload.password)

@router.post("/users", response_model=UserRead, status_code=201, summary="Create operational user", dependencies=[Depends(require_roles("admin"))])
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    return AuthService(db).register(payload.email, payload.full_name, payload.password, payload.role)
