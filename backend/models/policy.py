"""
Policy model — declarative security scope per agent.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

from backend.database import Base


class Policy(Base):
    __tablename__ = "policies"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    workspace_id = Column(
        UUID(as_uuid=True),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        nullable=False,
    )
    # JSONB arrays of allowed items with access levels
    # e.g. [{"id": "...", "name": "Payroll DB", "access_level": "read_write"}]
    allowed_data_sources = Column(JSONB, default=list)
    # e.g. [{"id": "...", "name": "CRM API", "access_level": "read_write"}]
    allowed_tools = Column(JSONB, default=list)
    # e.g. ["gpt-4", "gpt-3.5-turbo"]
    allowed_models = Column(JSONB, default=list)

    enforcement_mode = Column(String(20), default="enforce", nullable=False) # enforce, shadow, disabled
    
    is_active = Column(Boolean, default=True, nullable=False)
    created_by = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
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
