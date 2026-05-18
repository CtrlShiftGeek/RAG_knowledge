from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Float, JSON, Text
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from core.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class QueryLog(Base):
    __tablename__ = "query_logs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"))
    query_text = Column(Text, nullable=False)
    response_text = Column(Text)
    latency_ms = Column(Integer)
    tokens_used = Column(Integer)
    retrieval_latency_ms = Column(Integer)
    sources = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="query_logs")

    def __repr__(self):
        return f"<QueryLog(id={self.id}, user_id={self.user_id}, latency={self.latency_ms}ms)>"


class AnalyticsSummary(Base):
    __tablename__ = "analytics_summary"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    date = Column(String(10), nullable=False)
    total_queries = Column(Integer, default=0)
    avg_latency_ms = Column(Float, default=0)
    avg_tokens_used = Column(Float, default=0)
    unique_users = Column(Integer, default=0)
    failed_queries = Column(Integer, default=0)
    avg_retrieval_latency_ms = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<AnalyticsSummary(date={self.date}, queries={self.total_queries})>"