import os
import uuid
import aiofiles
from pathlib import Path
from datetime import datetime
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from models.document import Document, DocumentChunk, DocumentStatus
from ingestion.processor import processor
from core.config import settings


class DocumentService:
    def __init__(self):
        self.upload_dir = Path(settings.FAISS_INDEX_PATH).parent / "uploads"
        self.upload_dir.mkdir(exist_ok=True)

    async def save_uploaded_file(self, file, filename: str) -> str:
        file_ext = filename.split(".")[-1].lower()
        unique_filename = f"{uuid.uuid4()}.{file_ext}"
        file_path = self.upload_dir / unique_filename

        async with aiofiles.open(file_path, "wb") as f:
            content = await file.read()
            await f.write(content)

        return str(file_path)

    async def create_document(
        self,
        db: AsyncSession,
        title: str,
        file_path: str,
        file_type: str,
        file_size: int,
        uploaded_by: str,
        metadata: Optional[dict] = None
    ) -> Document:
        document = Document(
            title=title,
            file_path=file_path,
            file_type=file_type,
            file_size=file_size,
            uploaded_by=uploaded_by,
            status=DocumentStatus.PENDING.value,
            metadata=metadata
        )
        db.add(document)
        await db.commit()
        await db.refresh(document)

        return document

    async def get_documents(
        self,
        db: AsyncSession,
        page: int = 1,
        page_size: int = 20,
        status: Optional[str] = None
    ) -> tuple[list[Document], int]:
        query = select(Document).order_by(Document.created_at.desc())

        if status:
            query = query.where(Document.status == status)

        count_query = select(func.count()).select_from(query.subquery())
        total = await db.scalar(count_query)

        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        documents = result.scalars().all()

        return list(documents), total or 0

    async def get_document(self, db: AsyncSession, document_id: str) -> Optional[Document]:
        result = await db.execute(
            select(Document).where(Document.id == document_id)
        )
        return result.scalar_one_or_none()

    async def delete_document(self, db: AsyncSession, document_id: str) -> bool:
        document = await self.get_document(db, document_id)
        if not document:
            return False

        if document.file_path and os.path.exists(document.file_path):
            try:
                os.remove(document.file_path)
            except:
                pass

        processor.delete_document_chunks(document_id)

        await db.delete(document)
        await db.commit()

        return True

    async def get_document_chunks(
        self,
        db: AsyncSession,
        document_id: str,
        page: int = 1,
        page_size: int = 50
    ) -> tuple[list[DocumentChunk], int]:
        query = (
            select(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
        )

        count_query = select(func.count()).select_from(query.subquery())
        total = await db.scalar(count_query)

        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        chunks = result.scalars().all()

        return list(chunks), total or 0

    async def reindex_document(self, db: AsyncSession, document_id: str) -> bool:
        document = await self.get_document(db, document_id)
        if not document:
            return False

        processor.delete_document_chunks(document_id)

        document.status = DocumentStatus.PENDING.value
        await db.commit()

        import threading
        thread = threading.Thread(
            target=processor.process_document,
            args=(document_id,)
        )
        thread.start()

        return True


document_service = DocumentService()