from typing import List, Dict
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.data.preprocessing.pipeline import TextPreprocessor
from app.ml.ranking.ranker import WeightedRanker
from app.models.entities import CandidateProfile, JobDescription, MatchResult


class MatchingService:
    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.ranker = WeightedRanker()

    async def run_matching(self, user_id: str, job_id: str, candidate_ids: List[str], db: AsyncSession) -> List[MatchResult]:
        # Convert string IDs to UUID for database queries
        try:
            job_uuid = UUID(job_id) if isinstance(job_id, str) else job_id
            candidate_uuids = [UUID(cid) if isinstance(cid, str) else cid for cid in candidate_ids]
        except (ValueError, AttributeError) as e:
            raise ValueError(f"Invalid UUID format: {str(e)}") from e
        
        job = await self._get_job(user_id, job_uuid, db)
        candidates = await self._get_candidates(user_id, candidate_uuids, db)

        await self._clear_previous(job_uuid, candidate_uuids, db)

        results: List[MatchResult] = []
        for candidate in candidates:
            features = self._build_features(candidate, job)
            scores = self.ranker.score(
                resume_tokens=candidate.raw_text.split(),
                job_tokens=job.raw_text.split(),
                features=features,
            )
            strengths, weaknesses, gaps = self._diagnostics(features)
            explanation = self._explain(scores, strengths, weaknesses)
            match = MatchResult(
                user_id=user_id,
                job_id=job.id,
                candidate_id=candidate.id,
                aggregate_score=scores["aggregate"],
                feature_scores=scores,
                strengths=strengths,
                weaknesses=weaknesses,
                skill_gaps=gaps,
                explanation=explanation,
            )
            db.add(match)
            results.append(match)
        await db.commit()
        for match in results:
            await db.refresh(match)
        ranked = self.ranker.rank([m.feature_scores | {"candidate_id": str(m.candidate_id)} for m in results])
        ranked_map = {item["candidate_id"]: item["rank"] for item in ranked}
        for match in results:
            match.feature_scores["rank"] = ranked_map[str(match.candidate_id)]
        return results

    async def _get_job(self, user_id: str, job_id: UUID, db: AsyncSession) -> JobDescription:
        result = await db.execute(
            select(JobDescription).where(
                JobDescription.id == job_id,
                JobDescription.user_id == user_id,
            )
        )
        job = result.scalar_one_or_none()
        if not job:
            raise ValueError(f"Job not found with ID: {job_id}")
        return job

    async def _get_candidates(self, user_id: str, candidate_ids: List[UUID], db: AsyncSession) -> List[CandidateProfile]:
        stmt = select(CandidateProfile).where(
            CandidateProfile.user_id == user_id,
            CandidateProfile.id.in_(candidate_ids),
        )
        result = await db.execute(stmt)
        candidates = list(result.scalars().all())
        if not candidates:
            raise ValueError(f"No candidates found for given IDs: {candidate_ids}")
        return candidates

    async def _clear_previous(self, job_id: UUID, candidate_ids: List[UUID], db: AsyncSession) -> None:
        await db.execute(
            delete(MatchResult).where(
                MatchResult.job_id == job_id,
                MatchResult.candidate_id.in_(candidate_ids),
            )
        )

    def _build_features(self, candidate: CandidateProfile, job: JobDescription) -> Dict[str, List[str]]:
        return {
            "resume_skills": candidate.parsed_payload.get("skills", []),
            "job_keywords": job.parsed_payload.get("keywords", []),
            "resume_experience": candidate.parsed_payload.get("experience", []),
            "job_requirements": job.parsed_payload.get("requirements", []),
            "resume_education": candidate.parsed_payload.get("education", []),
        }

    def _diagnostics(self, features: Dict[str, List[str]]):
        strengths = list(set(features["resume_skills"]) & set(features["job_keywords"]))
        gaps = list(set(features["job_keywords"]) - set(features["resume_skills"]))
        weaknesses = list(set(features["resume_experience"]) - set(features["job_requirements"]))
        return strengths, weaknesses, gaps

    def _explain(self, scores: Dict[str, float], strengths: List[str], weaknesses: List[str]) -> str:
        return (
            f"Weighted score: {scores['aggregate']:.2f}. "
            f"Skill={scores['skill']:.2f}, Experience={scores['experience']:.2f}, "
            f"Education={scores['education']:.2f}, Keyword={scores['keyword']:.2f}. "
            f"Strengths: {', '.join(strengths) if strengths else 'None'}. "
            f"Weaknesses: {', '.join(weaknesses) if weaknesses else 'None'}."
        )
