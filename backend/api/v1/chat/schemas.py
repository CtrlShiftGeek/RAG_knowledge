from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid


class ChatMessageRequest(BaseModel):
    message: str = Field(..., min_length=1)
    conversation_id: Optional[uuid.UUID] = None
    include_sources: bool = True


class SourceDocument(BaseModel):
    id: uuid.UUID
    title: str
    chunk_index: int
    content: str
    page_number: Optional[int]
    score: float


class ChatMessageResponse(BaseModel):
    message_id: uuid.UUID
    conversation_id: uuid.UUID
    response: str
    sources: Optional[List[SourceDocument]]
    tokens_used: Optional[int]
    retrieval_latency_ms: Optional[int]
    total_latency_ms: int
    created_at: datetime


class StreamChunk(BaseModel):
    token: str
    done: bool = False


class ConversationCreateRequest(BaseModel):
    title: Optional[str] = None


class ConversationResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    title: Optional[str]
    created_at: datetime
    updated_at: datetime
    message_count: Optional[int] = 0

    class Config:
        from_attributes = True


class ConversationListResponse(BaseModel):
    conversations: List[ConversationResponse]
    total: int


class MessageResponse(BaseModel):
    id: uuid.UUID
    conversation_id: uuid.UUID
    role: str
    content: str
    created_at: datetime
    metadata: Optional[dict]

    class Config:
        from_attributes = True


class ConversationMessagesResponse(BaseModel):
    conversation: ConversationResponse
    messages: List[MessageResponse]