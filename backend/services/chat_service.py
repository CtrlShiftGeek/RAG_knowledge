import uuid
from typing import Optional, List, Callable
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from models.message import Conversation, Message
from rag.pipeline import pipeline
from rag.memory import memory
from core.config import settings


class ChatService:
    async def create_conversation(
        self,
        db: AsyncSession,
        user_id: str,
        title: Optional[str] = None
    ) -> Conversation:
        conversation = Conversation(
            user_id=user_id,
            title=title or "New Conversation"
        )
        db.add(conversation)
        await db.commit()
        await db.refresh(conversation)
        return conversation

    async def get_conversations(
        self,
        db: AsyncSession,
        user_id: str,
        limit: int = 50
    ) -> tuple[List[Conversation], int]:
        query = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(desc(Conversation.updated_at))
            .limit(limit)
        )

        count_query = (
            select(func.count())
            .select_from(Conversation)
            .where(Conversation.user_id == user_id)
        )
        total = await db.scalar(count_query)

        result = await db.execute(query)
        conversations = result.scalars().all()

        return list(conversations), total or 0

    async def get_conversation(
        self,
        db: AsyncSession,
        conversation_id: str,
        user_id: str
    ) -> Optional[Conversation]:
        result = await db.execute(
            select(Conversation)
            .where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        )
        return result.scalar_one_or_none

    async def delete_conversation(
        self,
        db: AsyncSession,
        conversation_id: str,
        user_id: str
    ) -> bool:
        conversation = await self.get_conversation(db, conversation_id, user_id)
        if not conversation:
            return False

        memory.clear_conversation(conversation_id)
        await db.delete(conversation)
        await db.commit()
        return True

    async def get_conversation_messages(
        self,
        db: AsyncSession,
        conversation_id: str,
        limit: int = 100
    ) -> List[Message]:
        result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def add_message(
        self,
        db: AsyncSession,
        conversation_id: str,
        role: str,
        content: str,
        metadata: Optional[dict] = None
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            metadata=metadata
        )
        db.add(message)

        result = await db.execute(
            select(Conversation).where(Conversation.id == conversation_id)
        )
        conversation = result.scalar_one_or_none()
        
        if conversation and role == "user":
            if not conversation.title or conversation.title == "New Conversation":
                conversation.title = content[:50] + "..." if len(content) > 50 else content

        await db.commit()
        await db.refresh(message)
        return message

    async def chat(
        self,
        db: AsyncSession,
        user_id: str,
        message: str,
        conversation_id: Optional[str] = None,
        stream_callback: Optional[Callable] = None
    ) -> tuple[Message, Message, dict]:
        if conversation_id:
            result = await db.execute(
                select(Conversation).where(Conversation.id == conversation_id)
            )
            conversation = result.scalar_one_or_none()
            if not conversation:
                conversation = await self.create_conversation(db, user_id)
                conversation_id = str(conversation.id)
            else:
                conversation.updated_at = datetime.utcnow()
                await db.commit()
        else:
            conversation = await self.create_conversation(db, user_id)
            conversation_id = str(conversation.id)

        user_message = await self.add_message(
            db=db,
            conversation_id=conversation_id,
            role="user",
            content=message
        )

        memory.add_message(conversation_id, "user", message)

        result = pipeline.process(
            query=message,
            conversation_id=conversation_id,
            stream_callback=stream_callback
        )

        assistant_message = await self.add_message(
            db=db,
            conversation_id=conversation_id,
            role="assistant",
            content=result["response"],
            metadata={
                "sources": result.get("sources", []),
                "retrieval_latency_ms": result.get("retrieval_latency_ms"),
                "total_latency_ms": result.get("total_latency_ms"),
                "tokens_used": result.get("tokens_used")
            }
        )

        memory.add_message(conversation_id, "assistant", result["response"])

        return user_message, assistant_message, result


chat_service = ChatService()