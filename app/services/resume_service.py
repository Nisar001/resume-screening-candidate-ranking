from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import UploadFile

from app.data.ingestion.file_loader import load_file
from app.data.parsing.resume_parser import parse_resume
from app.data.preprocessing.pipeline import TextPreprocessor
from app.models.entities import CandidateProfile


class ResumeService:
    def __init__(self):
        self.preprocessor = TextPreprocessor()

    async def ingest(self, user_id: str, file: UploadFile, db: AsyncSession) -> CandidateProfile:
        content = await file.read()
        filename = file.filename or "resume.txt"
        text, _ = load_file(content, filename)
        parsed = parse_resume(text)
        processed_text = self.preprocessor.transform(text)

        candidate = CandidateProfile(
            user_id=user_id,
            raw_text=processed_text,
            parsed_payload=parsed,
        )
        db.add(candidate)
        await db.commit()
        await db.refresh(candidate)
        return candidate

    async def get(self, user_id: str, candidate_id: str, db: AsyncSession) -> CandidateProfile:
        # Convert string UUID to UUID object for database query compatibility
        from uuid import UUID
        candidate_uuid = UUID(candidate_id) if isinstance(candidate_id, str) else candidate_id
        
        result = await db.execute(
            select(CandidateProfile).where(
                CandidateProfile.id == candidate_uuid,
                CandidateProfile.user_id == user_id,
            )
        )
        candidate = result.scalar_one_or_none()
        if not candidate:
            raise ValueError("Candidate not found")
        return candidate
