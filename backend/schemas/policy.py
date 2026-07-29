"""
Pydantic schemas for Policy CRUD.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class PolicyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    allowed_data_sources: List[Dict[str, Any]] = []
    allowed_tools: List[Dict[str, Any]] = []
    allowed_models: List[str] = []
    is_active: bool = True


class PolicyUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    allowed_data_sources: Optional[List[Dict[str, Any]]] = None
    allowed_tools: Optional[List[Dict[str, Any]]] = None
    allowed_models: Optional[List[str]] = None
    is_active: Optional[bool] = None


class PolicyOut(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    workspace_id: UUID
    allowed_data_sources: List[Dict[str, Any]]
    allowed_tools: List[Dict[str, Any]]
    allowed_models: List[str]
    is_active: bool
    created_by: Optional[UUID]
    created_at: datetime
    updated_at: Optional[datetime]

    # Enriched
    agent_count: int = 0

    model_config = {"from_attributes": True}


class PolicyViolationOut(BaseModel):
    id: UUID
    agent_id: UUID
    agent_name: str
    violation_detail: str
    resource: str
    timestamp: datetime
    severity: str
    status: str


class AccessMatrixEntry(BaseModel):
    agent_id: UUID
    agent_name: str
    data_source: str
    access_level: str    # "read", "read_write", "blocked"


class AccessMatrixOut(BaseModel):
    matrix: List[AccessMatrixEntry]
    agents: List[str]
    data_sources: List[str]
