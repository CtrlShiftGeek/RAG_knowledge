import json
from typing import List, Optional, Dict
from datetime import timedelta
from core.config import settings


class ConversationMemory:
    def __init__(self):
        self.in_memory_store: Dict[str, List[Dict]] = {}
        self.available = True

    def _get_key(self, conversation_id: str) -> str:
        return f"conversation:{conversation_id}:messages"

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict] = None
    ):
        key = self._get_key(conversation_id)
        if key not in self.in_memory_store:
            self.in_memory_store[key] = []
        
        message = {
            "role": role,
            "content": content,
            "metadata": metadata or {}
        }
        self.in_memory_store[key].append(message)
        
        # Keep only last 20 messages per conversation
        if len(self.in_memory_store[key]) > 20:
            self.in_memory_store[key] = self.in_memory_store[key][-20:]

    def get_recent_messages(
        self,
        conversation_id: str,
        max_messages: int = 10
    ) -> List[Dict]:
        key = self._get_key(conversation_id)
        messages = self.in_memory_store.get(key, [])
        return messages[-max_messages:]

    def get_context_messages(
        self,
        conversation_id: str,
        last_n: int = 5
    ) -> List[Dict]:
        return self.get_recent_messages(conversation_id, last_n)

    def clear_conversation(self, conversation_id: str):
        key = self._get_key(conversation_id)
        if key in self.in_memory_store:
            del self.in_memory_store[key]

    def get_memory_stats(self) -> dict:
        return {
            "available": True,
            "total_conversations": len(self.in_memory_store),
            "type": "in-memory"
        }


memory = ConversationMemory()