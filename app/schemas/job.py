from typing import List
from pydantic import BaseModel, ConfigDict


class JobCreateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    language: str
    requirements: List[str]
    keywords: List[str]


class JobDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    user_id: str
    language: str
    parsed_payload: dict
    raw_text: str
