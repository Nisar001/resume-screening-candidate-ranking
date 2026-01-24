from typing import List
from pydantic import BaseModel, ConfigDict, EmailStr
from datetime import datetime
from typing import Optional
from uuid import UUID


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    user_id: str
    notification_type: str
    title: str
    message: str
    is_read: bool
    read_at: Optional[datetime] = None
    created_at: datetime
    related_job_id: Optional[UUID] = None
    related_candidate_id: Optional[UUID] = None


class NotificationListResponse(BaseModel):
    notifications: List[NotificationResponse]
    total: int
    unread_count: int


class NotificationPreferenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    user_id: str
    email: str
    enable_email: bool
    enable_in_app: bool
    enable_webhook: bool
    webhook_url: str = None


class NotificationPreferenceUpdateRequest(BaseModel):
    email: Optional[str] = None
    enable_email: Optional[bool] = None
    enable_in_app: Optional[bool] = None
    enable_webhook: Optional[bool] = None
    webhook_url: Optional[str] = None
