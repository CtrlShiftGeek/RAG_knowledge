from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid


class FeedbackCreate(BaseModel):
    message_id: uuid.UUID
    feedback_type: Optional[str] = None
    score: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = None


class FeedbackResponse(BaseModel):
    id: uuid.UUID
    message_id: uuid.UUID
    user_id: uuid.UUID
    feedback_type: Optional[str]
    score: Optional[int]
    comment: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class FeedbackStatsResponse(BaseModel):
    total_feedback: int
    thumbs_up_count: int
    thumbs_down_count: int
    average_score: Optional[float]
    recent_feedback: list