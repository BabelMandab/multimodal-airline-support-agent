"""Small in-memory conversation store for the single-process demo server.

History is bounded and expires after inactivity. Use Redis or a database-backed
session store before deploying multiple workers or handling real passenger data.
"""
from collections import OrderedDict
from dataclasses import dataclass, field
from threading import RLock
from time import monotonic
from uuid import uuid4


@dataclass
class Conversation:
    messages: list[dict[str, str]] = field(default_factory=list)
    touched_at: float = field(default_factory=monotonic)


class ConversationStore:
    def __init__(self, max_conversations: int = 500, max_messages: int = 12, ttl_seconds: int = 3600):
        self.max_conversations = max_conversations
        self.max_messages = max_messages
        self.ttl_seconds = ttl_seconds
        self._items: OrderedDict[str, Conversation] = OrderedDict()
        self._lock = RLock()

    def _purge_expired(self) -> None:
        now = monotonic()
        expired = [key for key, value in self._items.items() if now - value.touched_at > self.ttl_seconds]
        for key in expired:
            self._items.pop(key, None)

    def get_or_create(self, conversation_id: str | None = None) -> tuple[str, list[dict[str, str]]]:
        with self._lock:
            self._purge_expired()
            key = conversation_id or str(uuid4())
            if key not in self._items:
                while len(self._items) >= self.max_conversations:
                    self._items.popitem(last=False)
                self._items[key] = Conversation()
            self._items.move_to_end(key)
            item = self._items[key]
            item.touched_at = monotonic()
            return key, list(item.messages)

    def append(self, conversation_id: str, user_message: str, assistant_message: str) -> None:
        with self._lock:
            self._purge_expired()
            item = self._items.setdefault(conversation_id, Conversation())
            item.messages.extend([
                {"role": "user", "content": user_message[:4000]},
                {"role": "assistant", "content": assistant_message[:4000]},
            ])
            item.messages = item.messages[-self.max_messages:]
            item.touched_at = monotonic()
            self._items.move_to_end(conversation_id)
            while len(self._items) > self.max_conversations:
                self._items.popitem(last=False)

    def clear(self, conversation_id: str) -> bool:
        with self._lock: 
            return self._items.pop(conversation_id, None) is not None

    def count(self) -> int:
        with self._lock:
            self._purge_expired()
            return len(self._items)


conversation_store = ConversationStore()
