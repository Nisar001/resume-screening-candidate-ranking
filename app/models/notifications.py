import enum
from sqlalchemy import Column, String, Text, ForeignKey, Boolean, DateTime, Enum, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.db import Base


def uuid_column() -> Column:
    from uuid import uuid4
    return Column(UUID(as_uuid=True), primary_key=True, default=uuid4, unique=True, nullable=False)


class NotificationTypeEnum(str, enum.Enum):
    MATCH_COMPLETED = "match_completed"
    GENAI_FEEDBACK_READY = "genai_feedback_ready"
    JOB_UPLOADED = "job_uploaded"
    RESUME_UPLOADED = "resume_uploaded"
    SYSTEM_ALERT = "system_alert"


class NotificationChannelEnum(str, enum.Enum):
    EMAIL = "email"
    IN_APP = "in_app"
    WEBHOOK = "webhook"


class Notification(Base):
    __tablename__ = "notifications"

    id = uuid_column()
    user_id = Column(String(128), nullable=False, index=True)
    notification_type = Column(Enum(NotificationTypeEnum), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    related_job_id = Column(UUID(as_uuid=True), ForeignKey("job_descriptions.id"), nullable=True)
    related_candidate_id = Column(UUID(as_uuid=True), ForeignKey("candidate_profiles.id"), nullable=True)
    is_read = Column(Boolean, default=False, index=True)
    read_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    expires_at = Column(DateTime, nullable=True)

    deliveries = relationship("NotificationDelivery", back_populates="notification", cascade="all, delete-orphan")


class NotificationDelivery(Base):
    __tablename__ = "notification_deliveries"

    id = uuid_column()
    notification_id = Column(UUID(as_uuid=True), ForeignKey("notifications.id"), nullable=False)
    channel = Column(Enum(NotificationChannelEnum), nullable=False)
    recipient = Column(String(255), nullable=False)
    status = Column(String(50), default="pending")
    attempts = Column(Integer, default=0)
    last_error = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    sent_at = Column(DateTime, nullable=True)

    notification = relationship("Notification", back_populates="deliveries")


class NotificationPreference(Base):
    __tablename__ = "notification_preferences"

    id = uuid_column()
    user_id = Column(String(128), nullable=False, unique=True, index=True)
    email = Column(String(255), nullable=False)
    enable_email = Column(Boolean, default=True)
    enable_in_app = Column(Boolean, default=True)
    enable_webhook = Column(Boolean, default=False)
    webhook_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
