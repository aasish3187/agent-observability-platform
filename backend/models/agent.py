"""
Agent model — the central entity being observed.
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
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from backend.database import Base


# ── Enums ────────────────────────────────────────


class AgentFramework(str, enum.Enum):
    langchain = "langchain"
    langgraph = "langgraph"
    crewai = "crewai"
    openai = "openai"
    autogen = "autogen"
    huggingface = "huggingface"
    custom = "custom"


class AgentStatus(str, enum.Enum):
    healthy = "healthy"
    warning = "warning"
    failed = "failed"
    unknown = "unknown"
    paused = "paused"


class DataClassification(str, enum.Enum):
    public = "public"
    internal = "internal"
    confidential = "confidential"
    restricted = "restricted"


# ── Agent ────────────────────────────────────────


class Agent(Base):
    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    owner_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    team_id = Column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="SET NULL"), nullable=True
    )
    framework = Column(Enum(AgentFramework), default=AgentFramework.custom, nullable=False)
    models_used = Column(JSONB, default=list)          # ["gpt-4", "gpt-3.5-turbo"]
    tools_used = Column(JSONB, default=list)            # ["CRM API", "Stripe"]
    policy_id = Column(
        UUID(as_uuid=True), ForeignKey("policies.id", ondelete="SET NULL"), nullable=True
    )
    status = Column(Enum(AgentStatus), default=AgentStatus.unknown, nullable=False)
    data_classification = Column(
        Enum(DataClassification), default=DataClassification.internal, nullable=False
    )
    workspace_id = Column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False
    )
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    last_active_at = Column(DateTime(timezone=True), nullable=True)

    # relationships
    owner = relationship("User", foreign_keys=[owner_id], lazy="selectin")
    team = relationship("Team", back_populates="agents", lazy="selectin")
    policy = relationship("Policy", foreign_keys=[policy_id], lazy="selectin")
    events = relationship("Event", back_populates="agent", lazy="noload")
    cost_records = relationship("CostRecord", back_populates="agent", lazy="noload")
