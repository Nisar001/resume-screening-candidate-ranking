from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class CandidateCreateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    language: str
    skills: List[str]
    experience: List[str]
    education: List[str]


class CandidateDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    user_id: str
    language: str
    parsed_payload: dict
    raw_text: str
