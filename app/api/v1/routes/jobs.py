from fastapi import APIRouter, Depends, UploadFile, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.db import get_db
from app.core.security import get_user_context
from app.schemas.job import JobCreateResponse, JobDetail
from app.services.job_service import JobService

router = APIRouter()
service = JobService()


@router.post("/upload", response_model=JobCreateResponse)
async def upload_job_description(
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
        job = await service.ingest(user_id, file, db)
        return JobCreateResponse(
            id=str(job.id),
            language=job.language,
            requirements=job.parsed_payload.get("requirements", []),
            keywords=job.parsed_payload.get("keywords", []),
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Upload failed: {str(exc)}") from exc


@router.get("/{job_id}", response_model=JobDetail)
async def get_job(
    job_id: str,
    user_id: str = Depends(get_user_context),
    db: AsyncSession = Depends(get_db),
):
    try:
        job = await service.get(user_id, job_id, db)
        return job
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
