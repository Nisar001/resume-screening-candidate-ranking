from fastapi import APIRouter, Depends, UploadFile, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.db import get_db
from app.core.security import get_user_context
from app.schemas.candidate import CandidateCreateResponse, CandidateDetail
from app.services.resume_service import ResumeService

router = APIRouter()
service = ResumeService()


@router.post("/upload", response_model=CandidateCreateResponse)
async def upload_resume(
    file: UploadFile,
    user_id: str = Depends(get_user_context),
    db: AsyncSession = Depends(get_db),
):
    try:
        # Validate file
        if not file.filename:
            raise ValueError("No file provided")
        
        # Check file size (10MB limit)
        content = await file.read()
        if len(content) > 10 * 1024 * 1024:
            raise ValueError("File size exceeds 10MB limit")
        
        # Validate file extension
        allowed_extensions = [".pdf", ".docx", ".doc", ".txt"]
        file_ext = file.filename[file.filename.rfind("."):].lower() if "." in file.filename else ""
        if file_ext not in allowed_extensions:
            raise ValueError(f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}")
        
        # Reset file pointer and ingest
        await file.seek(0)
        candidate = await service.ingest(user_id, file, db)
        return CandidateCreateResponse(
            id=str(candidate.id),
            language=candidate.language,
            skills=candidate.parsed_payload.get("skills", []),
            experience=candidate.parsed_payload.get("experience", []),
            education=candidate.parsed_payload.get("education", []),
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Upload failed: {str(exc)}") from exc


@router.get("/{candidate_id}", response_model=CandidateDetail)
async def get_candidate(
    candidate_id: str,
    user_id: str = Depends(get_user_context),
    db: AsyncSession = Depends(get_db),
):
    try:
        candidate = await service.get(user_id, candidate_id, db)
        return candidate
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
