import uuid
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime

from models.feedback import Feedback


class FeedbackService:
    async def create_feedback(
        self,
        db: AsyncSession,
        user_id: str,
        message_id: str,
        feedback_type: Optional[str] = None,
        score: Optional[int] = None,
        comment: Optional[str] = None
    ) -> Feedback:
        feedback = Feedback(
            user_id=uuid.UUID(user_id),
            message_id=uuid.UUID(message_id),
            feedback_type=feedback_type,
            score=score,
            comment=comment
        )
        db.add(feedback)
        await db.commit()
        await db.refresh(feedback)
        return feedback

    async def get_feedback(
        self,
        db: AsyncSession,
        page: int = 1,
        page_size: int = 50
    ) -> tuple[list[Feedback], int]:
        query = select(Feedback).order_by(Feedback.created_at.desc())

        count_query = select(func.count()).select_from(query.subquery())
        total = await db.scalar(count_query)

        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        feedbacks = result.scalars().all()

        return list(feedbacks), total or 0

    async def get_stats(self, db: AsyncSession) -> dict:
        total_result = await db.execute(select(func.count(Feedback.id)))
        total = total_result.scalar() or 0

        thumbs_up_result = await db.execute(
            select(func.count(Feedback.id)).where(Feedback.feedback_type == "thumbs_up")
        )
        thumbs_up = thumbs_up_result.scalar() or 0

        thumbs_down_result = await db.execute(
            select(func.count(Feedback.id)).where(Feedback.feedback_type == "thumbs_down")
        )
        thumbs_down = thumbs_down_result.scalar() or 0

        avg_score_result = await db.execute(
            select(func.avg(Feedback.score)).where(Feedback.score.isnot(None))
        )
        avg_score = avg_score_result.scalar()

        recent_result = await db.execute(
            select(Feedback).order_by(Feedback.created_at.desc()).limit(10)
        )
        recent = list(recent_result.scalars().all())

        return {
            "total_feedback": total,
            "thumbs_up_count": thumbs_up,
            "thumbs_down_count": thumbs_down,
            "average_score": round(avg_score, 2) if avg_score else None,
            "recent_feedback": [
                {
                    "id": str(f.id),
                    "feedback_type": f.feedback_type,
                    "score": f.score,
                    "comment": f.comment,
                    "created_at": f.created_at.isoformat()
                }
                for f in recent
            ]
        }


feedback_service = FeedbackService()