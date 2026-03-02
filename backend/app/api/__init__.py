from fastapi import APIRouter
from .auth import router as auth_router
from .cases import router as cases_router
from .clients import router as clients_router
from .documents import router as documents_router
from .analytics import router as analytics_router
from .ai import router as ai_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(cases_router, prefix="/cases", tags=["Cases"])
api_router.include_router(clients_router, prefix="/clients", tags=["Clients"])
api_router.include_router(documents_router, prefix="/documents", tags=["Documents"])
api_router.include_router(analytics_router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(ai_router, prefix="/ai", tags=["AI"])
