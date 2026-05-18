from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
import json

from core.database import get_db
from services.chat_service import chat_service
from api.v1.chat.schemas import (
    ChatMessageRequest,
    ChatMessageResponse,
    StreamChunk,
    ConversationCreateRequest,
    ConversationResponse,
    ConversationListResponse,
    ConversationMessagesResponse,
    MessageResponse,
    SourceDocument
)

router = APIRouter(prefix="/chat", tags=["Chat"])

DEMO_USER_ID = "demo-user"

@router.post("", response_model=ChatMessageResponse)
async def send_message(
    request: ChatMessageRequest,
    db: AsyncSession = Depends(get_db)
):
    user_message, assistant_message, result = await chat_service.chat(
        db=db,
        user_id=DEMO_USER_ID,
        message=request.message,
        conversation_id=str(request.conversation_id) if request.conversation_id else None
    )

    sources = None
    if request.include_sources and result.get("sources"):
        sources = [
            SourceDocument(
                id=uuid.UUID(src.get("id", str(uuid.uuid4()))),
                title="Document",
                chunk_index=0,
                content=src.get("content", "")[:200],
                page_number=src.get("page_number"),
                score=src.get("score", 0)
            )
            for src in result["sources"]
        ]

    return ChatMessageResponse(
        message_id=assistant_message.id,
        conversation_id=assistant_message.conversation_id,
        response=result["response"],
        sources=sources,
        tokens_used=result.get("tokens_used"),
        retrieval_latency_ms=result.get("retrieval_latency_ms"),
        total_latency_ms=result.get("total_latency_ms", 0),
        created_at=assistant_message.created_at
    )

@router.post("/stream")
async def stream_message(
    request: ChatMessageRequest,
    db: AsyncSession = Depends(get_db)
):
    async def generate():
        collected_response = ""

        async def stream_callback(token: str):
            nonlocal collected_response
            collected_response += token
            chunk = StreamChunk(token=token, done=False).model_dump_json()
            yield f"data: {chunk}\n\n"

        try:
            user_message, assistant_message, result = await chat_service.chat(
                db=db,
                user_id=DEMO_USER_ID,
                message=request.message,
                conversation_id=str(request.conversation_id) if request.conversation_id else None,
                stream_callback=stream_callback
            )
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

        yield f"data: {json.dumps({'done': True})}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive"
        }
    )

@router.get("/conversations", response_model=ConversationListResponse)
async def list_conversations(
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    conversations, total = await chat_service.get_conversations(
        db=db,
        user_id=DEMO_USER_ID,
        limit=limit
    )

    return ConversationListResponse(
        conversations=[
            ConversationResponse(
                id=conv.id,
                user_id=conv.user_id,
                title=conv.title,
                created_at=conv.created_at,
                updated_at=conv.updated_at,
                message_count=0
            )
            for conv in conversations
        ],
        total=total
    )

@router.post("/conversations", response_model=ConversationResponse)
async def create_conversation(
    request: ConversationCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    conversation = await chat_service.create_conversation(
        db=db,
        user_id=DEMO_USER_ID,
        title=request.title
    )

    return ConversationResponse(
        id=conversation.id,
        user_id=conversation.user_id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=0
    )

@router.get("/conversations/{conversation_id}", response_model=ConversationMessagesResponse)
async def get_conversation_messages(
    conversation_id: str,
    db: AsyncSession = Depends(get_db)
):
    conversation = await chat_service.get_conversation(
        db=db,
        conversation_id=conversation_id,
        user_id=DEMO_USER_ID
    )

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = await chat_service.get_conversation_messages(
        db=db,
        conversation_id=conversation_id
    )

    return ConversationMessagesResponse(
        conversation=ConversationResponse(
            id=conversation.id,
            user_id=conversation.user_id,
            title=conversation.title,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
            message_count=len(messages)
        ),
        messages=[
            MessageResponse(
                id=msg.id,
                conversation_id=msg.conversation_id,
                role=msg.role,
                content=msg.content,
                created_at=msg.created_at,
                metadata=msg.metadata
            )
            for msg in messages
        ]
    )

@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    db: AsyncSession = Depends(get_db)
):
    success = await chat_service.delete_conversation(
        db=db,
        conversation_id=conversation_id,
        user_id=DEMO_USER_ID
    )
    if not success:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"message": "Conversation deleted"}