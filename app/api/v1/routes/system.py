from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.system import HealthResponse

settings = get_settings()

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="ok", service=settings.app_name)
