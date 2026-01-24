from fastapi import APIRouter

from app.api.v1.routes import resumes, jobs, match, genai, system, notifications, websocket

api_router = APIRouter()
api_router.include_router(system.router, prefix="/system", tags=["system"])
api_router.include_router(resumes.router, prefix="/resumes", tags=["resumes"])
api_router.include_router(jobs.router, prefix="/job", tags=["jobs"])
api_router.include_router(match.router, prefix="/match", tags=["matching"])
api_router.include_router(genai.router, prefix="/genai", tags=["genai"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(websocket.router, tags=["websocket"])
