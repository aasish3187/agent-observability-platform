"""
AlertRule and Alert models.
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from backend.database import Base


class AlertMetric(str, enum.Enum):
    error_rate = "error_rate"
    latency = "latency"
    cost = "cost"
    policy_violation = "policy_violation"


class AlertOperator(str, enum.Enum):
    gt = "gt"   # greater than
    lt = "lt"   # less than
    eq = "eq"   # equal


class AlertSeverity(str, enum.Enum):
    critical = "critical"
    warning = "warning"
    info = "info"


class AlertStatus(str, enum.Enum):
    active = "active"
    acknowledged = "acknowledged"
    resolved = "resolved"
    snoozed = "snoozed"


# ── Alert Rule ───────────────────────────────────


class AlertRule(Base):
    __tablename__ = "alert_rules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    workspace_id = Column(
        UUID(as_uuid=True),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        nullable=False,
    )
    metric = Column(Enum(AlertMetric), nullable=False)
    operator = Column(Enum(AlertOperator), default=AlertOperator.gt, nullable=False)
    threshold = Column(Float, nullable=False)
    duration_minutes = Column(Integer, default=5)
    severity = Column(Enum(AlertSeverity), default=AlertSeverity.warning, nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    # null = applies to all agents
    agent_ids = Column(JSONB, nullable=True)
    # [{"type": "slack", "target": "#ai-ops"}, {"type": "email", "target": "ops@co.com"}]
    notify_channels = Column(JSONB, default=list)
    suppress_minutes = Column(Integer, default=10)
    auto_resolve_minutes = Column(Integer, default=60)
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

    # relationships
    alerts = relationship("Alert", back_populates="rule", lazy="noload")


# ── Alert Instance ───────────────────────────────


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_id = Column(
        UUID(as_uuid=True),
        ForeignKey("alert_rules.id", ondelete="CASCADE"),
        nullable=True,
    )
    agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=True,
    )
    severity = Column(Enum(AlertSeverity), nullable=False)
    message = Column(Text, nullable=False)
    details = Column(JSONB, default=dict)
    status = Column(Enum(AlertStatus), default=AlertStatus.active, nullable=False)
    workspace_id = Column(
        UUID(as_uuid=True),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        nullable=False,
    )
    triggered_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    acknowledged_at = Column(DateTime(timezone=True), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    acknowledged_by = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    # relationships
    rule = relationship("AlertRule", back_populates="alerts", lazy="selectin")
    agent = relationship("Agent", lazy="selectin")
