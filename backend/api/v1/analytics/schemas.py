from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class AnalyticsOverview(BaseModel):
    total_queries: int
    total_users: int
    total_documents: int
    avg_latency_ms: float
    avg_tokens_used: float
    success_rate: float
    avg_retrieval_latency_ms: float


class UsageTrendPoint(BaseModel):
    date: str
    queries: int
    unique_users: int
    avg_latency: float


class UsageTrendsResponse(BaseModel):
    trends: List[UsageTrendPoint]
    period: str


class TopicStats(BaseModel):
    topic: str
    count: int
    percentage: float


class TopTopicsResponse(BaseModel):
    topics: List[TopicStats]


class PerformanceMetrics(BaseModel):
    avg_response_time: float
    p50_latency: float
    p90_latency: float
    p99_latency: float
    avg_tokens: float
    retrieval_avg_time: float


class DailyStats(BaseModel):
    date: str
    total_queries: int
    successful_queries: int
    failed_queries: int
    avg_latency_ms: float
    avg_tokens: int


class QueryLogResponse(BaseModel):
    id: str
    user_email: str
    query: str
    response: Optional[str]
    latency_ms: int
    tokens_used: Optional[int]
    sources: Optional[List[dict]]
    created_at: datetime


class QueryLogsResponse(BaseModel):
    logs: List[QueryLogResponse]
    total: int
    page: int
    page_size: int