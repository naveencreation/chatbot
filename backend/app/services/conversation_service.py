import uuid
from typing import List, Dict, Optional
from datetime import datetime
import json
import redis
from app.core.logging import get_logger
from app.core.config import get_settings

settings = get_settings()

logger = get_logger(__name__)

SESSION_TTL_SECONDS = 3600  # 1 hour
MAX_HISTORY_LENGTH = 20


class ConversationService:
    def __init__(self):
        # try to use redis to persist sessions across instances; fall back to in-memory store if unavailable
        self._store: Dict[str, List[Dict]] = {}
        try:
            self._redis = redis.from_url(settings.redis_url or "redis://localhost:6379/0")
            # ping to validate connection
            self._redis.ping()
        except Exception:
            logger.warning("redis_unavailable_falling_back")
            self._redis = None

    def create_session(self) -> str:
        session_id = str(uuid.uuid4())
        data = json.dumps([])
        if self._redis:
            self._redis.setex(f"session:{session_id}", SESSION_TTL_SECONDS, data)
        else:
            self._store[session_id] = []
        logger.info("session_created", session_id=session_id)
        return session_id

    def get_session(self, session_id: str) -> Optional[List[Dict]]:
        if self._redis:
            data = self._redis.get(f"session:{session_id}")
            if data:
                try:
                    return json.loads(data)
                except Exception:
                    return []
            return None
        else:
            return self._store.get(session_id)

    def get_or_create_session(self, session_id: Optional[str]) -> str:
        if session_id and self.get_session(session_id) is not None:
            return session_id
        return self.create_session()

    def add_message(self, session_id: str, role: str, content: str) -> None:
        history = self.get_session(session_id) or []
        history.append({"role": role, "content": content, "timestamp": datetime.utcnow().isoformat()})
        if len(history) > MAX_HISTORY_LENGTH:
            history = history[-MAX_HISTORY_LENGTH:]
        if self._redis:
            self._redis.setex(f"session:{session_id}", SESSION_TTL_SECONDS, json.dumps(history))
        else:
            self._store[session_id] = history

    def get_history(self, session_id: str) -> List[Dict]:
        return self.get_session(session_id) or []

    def clear_session(self, session_id: str) -> None:
        if self._redis:
            self._redis.delete(f"session:{session_id}")
        else:
            self._store.pop(session_id, None)
        logger.info("session_cleared", session_id=session_id)


_conversation_service_instance = None


def get_conversation_service() -> ConversationService:
    global _conversation_service_instance
    if _conversation_service_instance is None:
        _conversation_service_instance = ConversationService()
    return _conversation_service_instance
