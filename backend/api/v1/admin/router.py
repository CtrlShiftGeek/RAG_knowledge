from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import uuid

from core.database import get_db
from core.security import get_current_active_user, require_role
from models.user import User
from services.admin_service import admin_service
from api.v1.documents.schemas import DocumentResponse
from api.v1.auth.schemas import UserResponse

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/users")
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    role: Optional[str] = None,
    current_user: User = Depends(require_role(["admin"])),
    db: AsyncSession = Depends(get_db)
):
    users, total = await admin_service.get_users(db, page, page_size, role)

    return {
        "users": [
            UserResponse(
                id=u.id,
                email=u.email,
                full_name=u.full_name,
                role=u.role.value,
                is_active=u.is_active,
                created_at=u.created_at
            )
            for u in users
        ],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.put("/users/{user_id}")
async def update_user(
    user_id: str,
    role: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(require_role(["admin"])),
    db: AsyncSession = Depends(get_db)
):
    user = await admin_service.update_user(db, user_id, role, is_active)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "message": "User updated successfully",
        "user": UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role.value,
            is_active=user.is_active,
            created_at=user.created_at
        )
    }


@router.get("/jobs")
async def get_ingestion_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_role(["admin"])),
    db: AsyncSession = Depends(get_db)
):
    jobs, total = await admin_service.get_ingestion_jobs(db, page, page_size)

    return {
        "jobs": [
            DocumentResponse(
                id=d.id,
                title=d.title,
                file_type=d.file_type,
                file_size=d.file_size,
                status=d.status,
                error_message=d.error_message,
                uploaded_by=d.uploaded_by,
                created_at=d.created_at,
                updated_at=d.updated_at,
                metadata=d.metadata
            )
            for d in jobs
        ],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.post("/reindex-all")
async def reindex_all_documents(
    current_user: User = Depends(require_role(["admin"])),
    db: AsyncSession = Depends(get_db)
):
    result = await admin_service.reindex_all_documents(db)
    return result


@router.get("/system")
async def get_system_stats(
    current_user: User = Depends(require_role(["admin"])),
    db: AsyncSession = Depends(get_db)
):
    stats = await admin_service.get_system_stats(db)
    return stats