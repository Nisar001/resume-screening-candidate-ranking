from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.db import get_db
from app.core.security import get_user_context
from app.schemas.genai import GenAIRequest, GenAIResponse
from app.services.resume_service import ResumeService
from app.services.job_service import JobService
from app.genai.feedback_engine import FeedbackEngine

router = APIRouter()
resume_service = ResumeService()
job_service = JobService()

def get_feedback_engine() -> FeedbackEngine:
    """Lazy load FeedbackEngine to ensure Settings are current."""
    return FeedbackEngine()


@router.post("/resume-feedback", response_model=GenAIResponse)
async def resume_feedback(
    payload: GenAIRequest,
    user_id: str = Depends(get_user_context),
    db: AsyncSession = Depends(get_db),
):
    feedback_engine = get_feedback_engine()
    try:
        candidate = await resume_service.get(user_id, payload.candidate_id, db)
        if not candidate:
            raise ValueError("Candidate not found")
        job = await job_service.get(user_id, payload.job_id, db)
        if not job:
            raise ValueError("Job not found")
        feedback = await feedback_engine.resume_feedback(candidate.raw_text, job.raw_text)
        if feedback:
            return GenAIResponse(feedback=feedback)
        return GenAIResponse(feedback="GenAI service unavailable. Please ensure GEMINI_API_KEY is configured.")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except Exception:  # noqa: BLE001
        return GenAIResponse(feedback="GenAI service unavailable. Please ensure GEMINI_API_KEY is configured.")


@router.post("/jd-alignment", response_model=GenAIResponse)
async def jd_alignment(
    payload: GenAIRequest,
    user_id: str = Depends(get_user_context),
    db: AsyncSession = Depends(get_db),
):
    feedback_engine = get_feedback_engine()
    try:
        candidate = await resume_service.get(user_id, payload.candidate_id, db)
        if not candidate:
            raise ValueError("Candidate not found")
        job = await job_service.get(user_id, payload.job_id, db)
        if not job:
            raise ValueError("Job not found")
        feedback = await feedback_engine.jd_alignment(candidate.raw_text, job.raw_text)
        if feedback:
            return GenAIResponse(feedback=feedback)
        return GenAIResponse(feedback="GenAI service unavailable. Please ensure GEMINI_API_KEY is configured.")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except Exception:  # noqa: BLE001
        return GenAIResponse(feedback="GenAI service unavailable. Please ensure GEMINI_API_KEY is configured.")
