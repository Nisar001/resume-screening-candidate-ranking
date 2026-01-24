from pydantic import BaseModel


class GenAIRequest(BaseModel):
    candidate_id: str
    job_id: str


class GenAIResponse(BaseModel):
    feedback: str
