from fastapi import APIRouter, UploadFile, File, Query, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import os
import uuid

from core.database import get_db

router = APIRouter(prefix="/documents", tags=["Documents"])

ALLOWED_EXTENSIONS = {"pdf", "docx", "doc", "txt", "md", "markdown"}

def get_file_type(filename: str) -> str:
    return filename.split(".")[-1].lower()

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    file_ext = get_file_type(file.filename)
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Save file
    upload_dir = os.path.join(os.path.dirname(__file__), "../../uploads")
    os.makedirs(upload_dir, exist_ok=True)
    
    unique_filename = f"{uuid.uuid4()}.{file_ext}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)
    
    file_size = len(content)

    # Create document in DB
    from models.document import Document, DocumentStatus
    from datetime import datetime
    
    document = Document(
        id=str(uuid.uuid4()),
        title=file.filename,
        file_path=file_path,
        file_type=file_ext,
        file_size=file_size,
        status=DocumentStatus.COMPLETED.value,
        uploaded_by="demo-user",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    db.add(document)
    await db.commit()
    
    # Process document in background
    import threading
    from ingestion.processor import process_document_background
    thread = threading.Thread(target=process_document_background, args=(str(document.id), file_path, file_ext))
    thread.start()
    
    return {
        "id": document.id,
        "title": document.title,
        "status": document.status,
        "message": "Document uploaded successfully!"
    }

@router.get("")
async def list_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    from models.document import Document
    from sqlalchemy import select, func
    
    query = select(Document).order_by(Document.created_at.desc())
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)
    
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    documents = result.scalars().all()
    
    return {
        "documents": [
            {
                "id": doc.id,
                "title": doc.title,
                "file_type": doc.file_type,
                "file_size": doc.file_size,
                "status": doc.status,
                "created_at": doc.created_at.isoformat() if doc.created_at else None,
                "updated_at": doc.updated_at.isoformat() if doc.updated_at else None
            }
            for doc in documents
        ],
        "total": total or 0,
        "page": page,
        "page_size": page_size
    }

@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    from models.document import Document
    from sqlalchemy import select
    
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()
    
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete file
    if doc.file_path and os.path.exists(doc.file_path):
        os.remove(doc.file_path)
    
    await db.delete(doc)
    await db.commit()
    
    return {"message": "Document deleted"}