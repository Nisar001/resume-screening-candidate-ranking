from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.db import get_db
from app.core.security import get_user_context
from app.schemas.matching import MatchRequest, RankedCandidatesResponse, MatchResponse
from app.services.matching_service import MatchingService
from app.services.ranking_service import RankingService

router = APIRouter()
match_service = MatchingService()
ranking_service = RankingService()


@router.post("/run", response_model=RankedCandidatesResponse)
async def run_match(
    payload: MatchRequest,
    user_id: str = Depends(get_user_context),
    db: AsyncSession = Depends(get_db),
):
    try:
        if not payload.job_id:
            raise ValueError("job_id is required")
        if not payload.candidate_ids or len(payload.candidate_ids) == 0:
            raise ValueError("At least one candidate_id is required")
        
        results = await match_service.run_matching(user_id, payload.job_id, payload.candidate_ids, db)
        
        if not results:
            raise ValueError("No candidates were matched. Check if candidates exist and have valid data.")
        
        response_items = [
            MatchResponse(
                candidate_id=str(m.candidate_id),
                job_id=str(m.job_id),
                aggregate_score=m.aggregate_score,
                feature_scores=m.feature_scores,
                strengths=m.strengths,
                weaknesses=m.weaknesses,
                skill_gaps=m.skill_gaps,
                explanation=m.explanation,
            )
            for m in results
        ]
        return RankedCandidatesResponse(results=response_items)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Validation Error: {str(exc)}") from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Matching Error: {str(exc)}") from exc


@router.get("/candidates", response_model=RankedCandidatesResponse)
async def list_ranked_candidates(
    job_id: str,
    user_id: str = Depends(get_user_context),
    db: AsyncSession = Depends(get_db),
):
    try:
        if not job_id:
            raise ValueError("job_id is required")
        
        matches = await ranking_service.list_ranked(user_id, job_id, db)
        
        if not matches:
            return RankedCandidatesResponse(results=[])
        
        response_items = [
            MatchResponse(
                candidate_id=str(m.candidate_id),
                job_id=str(m.job_id),
                aggregate_score=m.aggregate_score,
                feature_scores=m.feature_scores,
                strengths=m.strengths,
                weaknesses=m.weaknesses,
                skill_gaps=m.skill_gaps,
                explanation=m.explanation,
            )
            for m in matches
        ]
        return RankedCandidatesResponse(results=response_items)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Validation Error: {str(exc)}") from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Error: {str(exc)}") from exc


@router.get("/candidate/{candidate_id}", response_model=MatchResponse)
async def candidate_details(
    candidate_id: str,
    job_id: str,
    user_id: str = Depends(get_user_context),
    db: AsyncSession = Depends(get_db),
):
    try:
        if not candidate_id:
            raise ValueError("candidate_id is required")
        if not job_id:
            raise ValueError("job_id is required")
        
        match = await ranking_service.get_details(user_id, candidate_id, job_id, db)
        
        if not match:
            raise ValueError(
                f"Match result not found for candidate {candidate_id} and job {job_id}. "
                "Run /match/run endpoint first to generate match results."
            )
        
        return MatchResponse(
            candidate_id=str(match.candidate_id),
            job_id=str(match.job_id),
            aggregate_score=match.aggregate_score,
            feature_scores=match.feature_scores,
            strengths=match.strengths,
            weaknesses=match.weaknesses,
            skill_gaps=match.skill_gaps,
            explanation=match.explanation,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error: {str(exc)}") from exc
