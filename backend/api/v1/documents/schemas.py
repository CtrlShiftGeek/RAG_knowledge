from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid


class DocumentUploadResponse(BaseModel):
    id: uuid.UUID
    title: str
    status: str
    message: str

    class Config:
        from_attributes = True


class DocumentResponse(BaseModel):
    id: uuid.UUID
    title: str
    file_type: Optional[str]
    file_size: Optional[int]
    status: str
    error_message: Optional[str]
    uploaded_by: Optional[uuid.UUID]
    created_at: datetime
    updated_at: datetime
    metadata: Optional[dict]

    class Config:
        from_attributes = True


class DocumentChunkResponse(BaseModel):
    id: uuid.UUID
    document_id: uuid.UUID
    chunk_index: int
    content: str
    page_number: Optional[int]

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    documents: List[DocumentResponse]
    total: int
    page: int
    page_size: int


class ReindexRequest(BaseModel):
    chunk_size: Optional[int] = 512
    chunk_overlap: Optional[int] = 50