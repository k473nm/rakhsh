"""Goal model: a user objective that Rakhsh works toward."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class GoalStatus(str, Enum):
    pending = "pending"
    planning = "planning"
    running = "running"
    done = "done"
    failed = "failed"
    cancelled = "cancelled"


class Goal(BaseModel):
    id: Optional[int] = None
    title: str = Field(..., min_length=1, max_length=200)
    description: str = ""
    status: GoalStatus = GoalStatus.pending
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def mark(self, status: GoalStatus) -> None:
        self.status = status
        self.updated_at = datetime.utcnow()