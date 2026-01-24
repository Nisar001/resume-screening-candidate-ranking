import uuid
from sqlalchemy import Column, String, Text, Float, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.db import Base


def uuid_column() -> Column:
    return Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True, nullable=False)


class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"

    id = uuid_column()
    user_id = Column(String(128), nullable=False, index=True)
    raw_text = Column(Text, nullable=False)
    language = Column(String(8), nullable=False, default="en")
    parsed_payload = Column(JSON, nullable=False, default=dict)

    match_results = relationship("MatchResult", back_populates="candidate")


class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = uuid_column()
    user_id = Column(String(128), nullable=False, index=True)
    raw_text = Column(Text, nullable=False)
    language = Column(String(8), nullable=False, default="en")
    parsed_payload = Column(JSON, nullable=False, default=dict)

    match_results = relationship("MatchResult", back_populates="job")


class MatchResult(Base):
    __tablename__ = "match_results"

    id = uuid_column()
    user_id = Column(String(128), nullable=False, index=True)
    job_id = Column(UUID(as_uuid=True), ForeignKey("job_descriptions.id"), nullable=False)
    candidate_id = Column(UUID(as_uuid=True), ForeignKey("candidate_profiles.id"), nullable=False)
    aggregate_score = Column(Float, nullable=False)
    feature_scores = Column(JSON, nullable=False)
    strengths = Column(JSON, nullable=False, default=list)
    weaknesses = Column(JSON, nullable=False, default=list)
    skill_gaps = Column(JSON, nullable=False, default=list)
    explanation = Column(Text, nullable=False)

    candidate = relationship("CandidateProfile", back_populates="match_results")
    job = relationship("JobDescription", back_populates="match_results")
