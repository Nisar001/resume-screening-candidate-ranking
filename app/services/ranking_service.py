from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.entities import MatchResult


class RankingService:
    async def list_ranked(self, user_id: str, job_id: str, db: AsyncSession) -> List[MatchResult]:
        # Convert string ID to UUID
        try:
            job_uuid = UUID(job_id) if isinstance(job_id, str) else job_id
        except (ValueError, AttributeError) as e:
            raise ValueError(f"Invalid job_id UUID format: {str(e)}") from e
        
        result = await db.execute(
            select(MatchResult)
            .where(MatchResult.user_id == user_id, MatchResult.job_id == job_uuid)
            .order_by(MatchResult.aggregate_score.desc())
        )
        matches = list(result.scalars().all())
        return matches

    async def get_details(self, user_id: str, candidate_id: str, job_id: str, db: AsyncSession) -> MatchResult:
        # Convert string IDs to UUID
        try:
            candidate_uuid = UUID(candidate_id) if isinstance(candidate_id, str) else candidate_id
            job_uuid = UUID(job_id) if isinstance(job_id, str) else job_id
        except (ValueError, AttributeError) as e:
            raise ValueError(f"Invalid UUID format: {str(e)}") from e
        
        result = await db.execute(
            select(MatchResult).where(
                MatchResult.user_id == user_id,
                MatchResult.candidate_id == candidate_uuid,
                MatchResult.job_id == job_uuid,
            )
        )
        match = result.scalar_one_or_none()
        if not match:
            raise ValueError("Match result not found")
        return match
