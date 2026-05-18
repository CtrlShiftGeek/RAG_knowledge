from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from core.database import get_db
from core.security import get_current_active_user
from models.user import User
from services.feedback_service import feedback_service
from api.v1.feedback.schemas import (
    FeedbackCreate,
    FeedbackResponse,
    FeedbackStatsResponse
)

router = APIRouter(prefix="/feedback", tags=["Feedback"])


@router.post("", response_model=FeedbackResponse)
async def create_feedback(
    request: FeedbackCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    feedback = await feedback_service.create_feedback(
        db=db,
        user_id=str(current_user.id),
        message_id=str(request.message_id),
        feedback_type=request.feedback_type,
        score=request.score,
        comment=request.comment
    )

    return FeedbackResponse(
        id=feedback.id,
        message_id=feedback.message_id,
        user_id=feedback.user_id,
        feedback_type=feedback.feedback_type,
        score=feedback.score,
        comment=feedback.comment,
        created_at=feedback.created_at
    )


@router.get("", response_model=list[FeedbackResponse])
async def list_feedback(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="Admin only")

    feedbacks, total = await feedback_service.get_feedback(db, page, page_size)

    return [
        FeedbackResponse(
            id=f.id,
            message_id=f.message_id,
            user_id=f.user_id,
            feedback_type=f.feedback_type,
            score=f.score,
            comment=f.comment,
            created_at=f.created_at
        )
        for f in feedbacks
    ]


@router.get("/stats", response_model=FeedbackStatsResponse)
async def get_feedback_stats(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="Admin only")

    stats = await feedback_service.get_stats(db)

    return FeedbackStatsResponse(**stats)