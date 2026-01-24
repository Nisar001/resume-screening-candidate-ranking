from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import UploadFile

from app.data.ingestion.file_loader import load_file
from app.data.parsing.job_parser import parse_job_description
from app.data.preprocessing.pipeline import TextPreprocessor
from app.models.entities import JobDescription


class JobService:
    def __init__(self):
        self.preprocessor = TextPreprocessor()

    async def ingest(self, user_id: str, file: UploadFile, db: AsyncSession) -> JobDescription:
        content = await file.read()
        filename = file.filename or "job.txt"
        text, _ = load_file(content, filename)
        parsed = parse_job_description(text)
        processed_text = self.preprocessor.transform(text)

        job = JobDescription(
            user_id=user_id,
            raw_text=processed_text,
            parsed_payload=parsed,
        )
        db.add(job)
        await db.commit()
        await db.refresh(job)
        return job

    async def get(self, user_id: str, job_id: str, db: AsyncSession) -> JobDescription:
        # Convert string UUID to UUID object for database query compatibility
        from uuid import UUID
        job_uuid = UUID(job_id) if isinstance(job_id, str) else job_id
        
        result = await db.execute(
            select(JobDescription).where(
                JobDescription.id == job_uuid,
                JobDescription.user_id == user_id,
            )
        )
        job = result.scalar_one_or_none()
        if not job:
            raise ValueError("Job description not found")
        return job
