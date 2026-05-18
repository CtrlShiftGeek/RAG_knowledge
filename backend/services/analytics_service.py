from typing import Optional, List
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from sqlalchemy.orm import joinedload
from sqlalchemy.sql import func as sql_func

from models.analytics import QueryLog
from models.user import User
from models.document import Document


class AnalyticsService:
    async def get_overview(self, db: AsyncSession) -> dict:
        queries_count_result = await db.execute(select(func.count(QueryLog.id)))
        total_queries = queries_count_result.scalar() or 0

        users_count_result = await db.execute(select(func.count(User.id)))
        total_users = users_count_result.scalar() or 0

        docs_count_result = await db.execute(select(func.count(Document.id)))
        total_documents = docs_count_result.scalar() or 0

        avg_latency_result = await db.execute(
            select(func.avg(QueryLog.latency_ms)).where(QueryLog.latency_ms.isnot(None))
        )
        avg_latency = avg_latency_result.scalar() or 0

        avg_tokens_result = await db.execute(
            select(func.avg(QueryLog.tokens_used)).where(QueryLog.tokens_used.isnot(None))
        )
        avg_tokens = avg_tokens_result.scalar() or 0

        failed_count_result = await db.execute(
            select(func.count(QueryLog.id)).where(QueryLog.response.is_(None))
        )
        failed = failed_count_result.scalar() or 0
        success_rate = ((total_queries - failed) / total_queries * 100) if total_queries > 0 else 100

        avg_retrieval_result = await db.execute(
            select(func.avg(QueryLog.retrieval_latency_ms)).where(QueryLog.retrieval_latency_ms.isnot(None))
        )
        avg_retrieval = avg_retrieval_result.scalar() or 0

        return {
            "total_queries": total_queries,
            "total_users": total_users,
            "total_documents": total_documents,
            "avg_latency_ms": round(avg_latency, 2),
            "avg_tokens_used": round(avg_tokens, 2) if avg_tokens else 0,
            "success_rate": round(success_rate, 2),
            "avg_retrieval_latency_ms": round(avg_retrieval, 2)
        }

    async def get_usage_trends(
        self,
        db: AsyncSession,
        days: int = 30
    ) -> List[dict]:
        start_date = datetime.utcnow() - timedelta(days=days)

        result = await db.execute(
            select(
                func.date(QueryLog.created_at).label("date"),
                func.count(QueryLog.id).label("queries"),
                func.count(func.distinct(QueryLog.user_id)).label("unique_users"),
                func.avg(QueryLog.latency_ms).label("avg_latency")
            )
            .where(QueryLog.created_at >= start_date)
            .group_by(func.date(QueryLog.created_at))
            .order_by(func.date(QueryLog.created_at))
        )

        return [
            {
                "date": str(row.date),
                "queries": row.queries,
                "unique_users": row.unique_users,
                "avg_latency": round(float(row.avg_latency or 0), 2)
            }
            for row in result.all()
        ]

    async def get_top_topics(self, db: AsyncSession, limit: int = 10) -> List[dict]:
        result = await db.execute(
            select(
                func.substr(QueryLog.query, 1, 50).label("topic"),
                func.count(QueryLog.id).label("count")
            )
            .group_by(func.substr(QueryLog.query, 1, 50))
            .order_by(desc(func.count(QueryLog.id)))
            .limit(limit)
        )

        total = sum(row.count for row in result.all())

        result = await db.execute(
            select(
                func.substr(QueryLog.query, 1, 50).label("topic"),
                func.count(QueryLog.id).label("count")
            )
            .group_by(func.substr(QueryLog.query, 1, 50))
            .order_by(desc(func.count(QueryLog.id)))
            .limit(limit)
        )

        return [
            {
                "topic": row.topic,
                "count": row.count,
                "percentage": round(row.count / total * 100, 2) if total > 0 else 0
            }
            for row in result.all()
        ]

    async def get_performance_metrics(self, db: AsyncSession) -> dict:
        latency_result = await db.execute(
            select(QueryLog.latency_ms).where(QueryLog.latency_ms.isnot(None))
        )
        latencies = [row.latency_ms for row in latency_result.all()]

        if not latencies:
            return {
                "avg_response_time": 0,
                "p50_latency": 0,
                "p90_latency": 0,
                "p99_latency": 0,
                "avg_tokens": 0,
                "retrieval_avg_time": 0
            }

        latencies_sorted = sorted(latencies)
        n = len(latencies_sorted)

        tokens_result = await db.execute(
            select(func.avg(QueryLog.tokens_used)).where(QueryLog.tokens_used.isnot(None))
        )
        avg_tokens = tokens_result.scalar() or 0

        retrieval_result = await db.execute(
            select(func.avg(QueryLog.retrieval_latency_ms)).where(QueryLog.retrieval_latency_ms.isnot(None))
        )
        avg_retrieval = retrieval_result.scalar() or 0

        return {
            "avg_response_time": round(sum(latencies) / n, 2),
            "p50_latency": round(latencies_sorted[int(n * 0.5)], 2),
            "p90_latency": round(latencies_sorted[int(n * 0.9)], 2),
            "p99_latency": round(latencies_sorted[int(n * 0.99)], 2) if n > 0 else 0,
            "avg_tokens": round(avg_tokens, 2),
            "retrieval_avg_time": round(avg_retrieval, 2)
        }

    async def get_query_logs(
        self,
        db: AsyncSession,
        page: int = 1,
        page_size: int = 50,
        user_id: Optional[str] = None
    ) -> tuple[List[dict], int]:
        query = (
            select(QueryLog)
            .options(joinedload(QueryLog.user))
            .order_by(desc(QueryLog.created_at))
        )

        if user_id:
            query = query.where(QueryLog.user_id == user_id)

        count_query = select(func.count()).select_from(query.subquery())
        total = await db.scalar(count_query)

        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        logs = result.scalars().all()

        return [
            {
                "id": str(log.id),
                "user_email": log.user.email if log.user else "Unknown",
                "query": log.query,
                "response": log.response,
                "latency_ms": log.latency_ms or 0,
                "tokens_used": log.tokens_used,
                "sources": log.sources,
                "created_at": log.created_at
            }
            for log in logs
        ], total or 0


analytics_service = AnalyticsService()