from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.security import get_current_active_user, require_role
from models.user import User
from services.analytics_service import analytics_service
from api.v1.analytics.schemas import (
    AnalyticsOverview,
    UsageTrendsResponse,
    TopTopicsResponse,
    PerformanceMetrics,
    QueryLogsResponse,
    QueryLogResponse
)

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=AnalyticsOverview)
async def get_analytics_overview(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    if current_user.role.value not in ["admin", "engineer"]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    overview = await analytics_service.get_overview(db)
    return AnalyticsOverview(**overview)


@router.get("/usage", response_model=UsageTrendsResponse)
async def get_usage_trends(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    if current_user.role.value not in ["admin", "engineer"]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    trends = await analytics_service.get_usage_trends(db, days)
    return UsageTrendsResponse(trends=trends, period=f"{days} days")


@router.get("/topics", response_model=TopTopicsResponse)
async def get_top_topics(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    if current_user.role.value not in ["admin", "engineer"]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    topics = await analytics_service.get_top_topics(db, limit)
    return TopTopicsResponse(topics=topics)


@router.get("/performance", response_model=PerformanceMetrics)
async def get_performance_metrics(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="Admin only")

    metrics = await analytics_service.get_performance_metrics(db)
    return PerformanceMetrics(**metrics)


@router.get("/logs", response_model=QueryLogsResponse)
async def get_query_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_role(["admin"])),
    db: AsyncSession = Depends(get_db)
):
    logs, total = await analytics_service.get_query_logs(db, page, page_size)
    return QueryLogsResponse(
        logs=[
            QueryLogResponse(**log)
            for log in logs
        ],
        total=total,
        page=page,
        page_size=page_size
    )


from fastapi import HTTPException