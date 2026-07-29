"""
AuditRecord model — immutable log of every agent action.
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    Enum,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from backend.database import Base


class AuditActionType(str, enum.Enum):
    agent_call = "agent_call"
    policy_update = "policy_update"
    config_change = "config_change"
    agent_created = "agent_created"
    agent_deleted = "agent_deleted"
    policy_violation = "policy_violation"
    alert_triggered = "alert_triggered"
    user_action = "user_action"


class AuditStatus(str, enum.Enum):
    allowed = "allowed"
    denied = "denied"


class AuditRecord(Base):
    __tablename__ = "audit_records"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(
        UUID(as_uuid=True),
        ForeignKey("events.id", ondelete="SET NULL"),
        nullable=True,
    )
    agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    workspace_id = Column(
        UUID(as_uuid=True),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        nullable=False,
    )
    action_type = Column(Enum(AuditActionType), nullable=False)
    resource = Column(String(500), nullable=True)
    status = Column(Enum(AuditStatus), default=AuditStatus.allowed, nullable=False)
    redacted_input = Column(Text, nullable=True)
    redacted_output = Column(Text, nullable=True)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    previous_hash = Column(String(64), nullable=True, index=True)
    integrity_hash = Column(String(64), nullable=True, index=True)
    timestamp = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # relationships
    agent = relationship("Agent", lazy="selectin")
    user = relationship("User", lazy="selectin")
