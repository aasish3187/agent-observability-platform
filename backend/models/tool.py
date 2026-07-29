"""
Tool and DataSource models.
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

from backend.database import Base


class ToolType(str, enum.Enum):
    api = "api"
    database = "database"
    service = "service"
    webhook = "webhook"


class DataSourceType(str, enum.Enum):
    database = "database"
    api = "api"
    file_store = "file_store"
    stream = "stream"


class SensitivityLevel(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class Tool(Base):
    __tablename__ = "tools"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    type = Column(Enum(ToolType), default=ToolType.api, nullable=False)
    description = Column(Text, nullable=True)
    sensitivity_level = Column(
        Enum(SensitivityLevel), default=SensitivityLevel.medium, nullable=False
    )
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


class DataSource(Base):
    __tablename__ = "data_sources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    type = Column(Enum(DataSourceType), default=DataSourceType.database, nullable=False)
    description = Column(Text, nullable=True)
    sensitivity_level = Column(
        Enum(SensitivityLevel), default=SensitivityLevel.medium, nullable=False
    )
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
