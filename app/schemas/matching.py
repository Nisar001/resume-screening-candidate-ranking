from typing import List, Dict
from pydantic import BaseModel, ConfigDict


class MatchRequest(BaseModel):
    job_id: str
    candidate_ids: List[str]


class MatchResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    candidate_id: str
    job_id: str
    aggregate_score: float
    feature_scores: Dict[str, float]
    strengths: List[str]
    weaknesses: List[str]
    skill_gaps: List[str]
    explanation: str


class RankedCandidatesResponse(BaseModel):
    results: List[MatchResponse]
