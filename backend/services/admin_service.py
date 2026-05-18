import uuid
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from datetime import datetime

from models.user import User, UserRole
from models.document import Document, DocumentStatus
from rag.vector_store import vector_store
from rag.retrieval import bm25_retrieval


class AdminService:
    async def get_users(
        self,
        db: AsyncSession,
        page: int = 1,
        page_size: int = 50,
        role: Optional[str] = None
    ) -> tuple[list[User], int]:
        query = select(User).order_by(User.created_at.desc())

        if role:
            query = query.where(User.role == UserRole(role))

        count_query = select(func.count()).select_from(query.subquery())
        total = await db.scalar(count_query)

        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        users = result.scalars().all()

        return list(users), total or 0

    async def update_user(
        self,
        db: AsyncSession,
        user_id: str,
        role: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> Optional[User]:
        result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
        user = result.scalar_one_or_none()

        if not user:
            return None

        if role:
            user.role = UserRole(role)
        if is_active is not None:
            user.is_active = is_active

        await db.commit()
        await db.refresh(user)
        return user

    async def get_ingestion_jobs(
        self,
        db: AsyncSession,
        page: int = 1,
        page_size: int = 50
    ) -> tuple[list[Document], int]:
        query = (
            select(Document)
            .where(Document.status.in_([DocumentStatus.PENDING.value, DocumentStatus.PROCESSING.value]))
            .order_by(Document.created_at.desc())
        )

        count_query = select(func.count()).select_from(query.subquery())
        total = await db.scalar(count_query)

        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        documents = result.scalars().all()

        return list(documents), total or 0

    async def reindex_all_documents(self, db: AsyncSession) -> dict:
        result = await db.execute(
            select(Document).where(Document.status == DocumentStatus.COMPLETED.value)
        )
        documents = result.scalars().all()

        vector_store.reset()
        bm25_retrieval.reset()

        return {
            "message": "Re-indexing started for all documents",
            "documents_count": len(documents)
        }

    async def get_system_stats(self, db: AsyncSession) -> dict:
        total_users_result = await db.execute(select(func.count(User.id)))
        total_users = total_users_result.scalar() or 0

        active_users_result = await db.execute(
            select(func.count(User.id)).where(User.is_active == True)
        )
        active_users = active_users_result.scalar() or 0

        total_docs_result = await db.execute(select(func.count(Document.id)))
        total_docs = total_docs_result.scalar() or 0

        completed_docs_result = await db.execute(
            select(func.count(Document.id)).where(Document.status == DocumentStatus.COMPLETED.value)
        )
        completed_docs = completed_docs_result.scalar() or 0

        vector_stats = vector_store.get_stats()

        return {
            "total_users": total_users,
            "active_users": active_users,
            "total_documents": total_docs,
            "completed_documents": completed_docs,
            "pending_documents": total_docs - completed_docs,
            "vector_store": vector_stats
        }


admin_service = AdminService()