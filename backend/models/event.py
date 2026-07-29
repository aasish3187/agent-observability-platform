"""
Event model — each invocation / call of an agent.
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from backend.database import Base


class EventStatus(str, enum.Enum):
    success = "success"
    error = "error"
    blocked = "blocked"


class Event(Base):
    __tablename__ = "events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    timestamp = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    model = Column(String(100), nullable=True)
    tokens_in = Column(Integer, default=0)
    tokens_out = Column(Integer, default=0)
    cost = Column(Numeric(12, 6), default=0)
    latency_ms = Column(Integer, default=0)
    tool_calls = Column(JSONB, default=list)           # [{"tool": "CRM", "action": "read"}]
    data_accessed = Column(JSONB, default=list)         # [{"source": "Payroll DB", "action": "read"}]
    status = Column(Enum(EventStatus), default=EventStatus.success, nullable=False)
    error_message = Column(Text, nullable=True)
    flagged_reason = Column(Text, nullable=True)
    workspace_id = Column(
        UUID(as_uuid=True),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        nullable=False,
    )
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # relationships
    agent = relationship("Agent", back_populates="events", lazy="selectin")
