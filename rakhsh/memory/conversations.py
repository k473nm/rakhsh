"""Persistent conversation history."""
from __future__ import annotations

from datetime import datetime
from sqlalchemy import text

from .db import get_session


def _now() -> str:
    return datetime.utcnow().isoformat()


class ConversationStore:
    def history(self, session_id: str, limit: int = 12) -> list[dict[str, str]]:
        with get_session() as session:
            rows = session.execute(
                text(
                    "SELECT role, content FROM conversation_messages "
                    "WHERE session_id=:session_id ORDER BY id DESC LIMIT :limit"
                ),
                {"session_id": session_id, "limit": limit},
            ).mappings().all()
        return [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]

    def add_message(self, session_id: str, role: str, content: str) -> None:
        with get_session() as session:
            session.execute(
                text(
                    "INSERT INTO conversation_messages(session_id, role, content, created_at) "
                    "VALUES(:session_id, :role, :content, :created_at)"
                ),
                {
                    "session_id": session_id,
                    "role": role,
                    "content": content,
                    "created_at": _now(),
                },
            )
            session.commit()
