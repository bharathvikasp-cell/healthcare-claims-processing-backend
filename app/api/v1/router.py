from fastapi import APIRouter
from app.api.v1 import auth, providers, members, claims, health

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(providers.router, prefix="/providers", tags=["Providers"])
api_router.include_router(members.router, prefix="/members", tags=["Members"])
api_router.include_router(claims.router, prefix="/claims", tags=["Claims"])
