"""
Pydantic schemas for Tools and DataSources.
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from backend.models.tool import DataSourceType, SensitivityLevel, ToolType


class ToolCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    type: ToolType = ToolType.api
    description: Optional[str] = None
    sensitivity_level: SensitivityLevel = SensitivityLevel.medium


class ToolOut(BaseModel):
    id: UUID
    name: str
    type: ToolType
    description: Optional[str]
    sensitivity_level: SensitivityLevel
    workspace_id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}


class DataSourceCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    type: DataSourceType = DataSourceType.database
    description: Optional[str] = None
    sensitivity_level: SensitivityLevel = SensitivityLevel.medium


class DataSourceOut(BaseModel):
    id: UUID
    name: str
    type: DataSourceType
    description: Optional[str]
    sensitivity_level: SensitivityLevel
    workspace_id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}
