"""
Pydantic schemas for Agent CRUD and metrics.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from backend.models.agent import AgentFramework, AgentStatus, DataClassification


class AgentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    team_id: Optional[UUID] = None
    framework: AgentFramework = AgentFramework.custom
    models_used: List[str] = []
    tools_used: List[str] = []
    policy_id: Optional[UUID] = None
    data_classification: DataClassification = DataClassification.internal


class AgentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    team_id: Optional[UUID] = None
    framework: Optional[AgentFramework] = None
    models_used: Optional[List[str]] = None
    tools_used: Optional[List[str]] = None
    policy_id: Optional[UUID] = None
    status: Optional[AgentStatus] = None
    data_classification: Optional[DataClassification] = None


class AgentOut(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    owner_id: Optional[UUID]
    team_id: Optional[UUID]
    framework: AgentFramework
    models_used: List[str]
    tools_used: List[str]
    policy_id: Optional[UUID]
    status: AgentStatus
    data_classification: DataClassification
    workspace_id: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    last_active_at: Optional[datetime]

    # Enriched fields (optional, populated on detail requests)
    owner_name: Optional[str] = None
    team_name: Optional[str] = None
    policy_name: Optional[str] = None

    model_config = {"from_attributes": True}


class AgentListOut(BaseModel):
    agents: List[AgentOut]
    total: int
    page: int
    page_size: int


class AgentMetrics(BaseModel):
    agent_id: UUID
    period: str                     # "24h", "7d", "30d"
    total_calls: int = 0
    total_errors: int = 0
    error_rate: float = 0.0
    total_cost: float = 0.0
    avg_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    calls_over_time: List[dict] = []     # [{"timestamp": ..., "count": ...}]
    cost_over_time: List[dict] = []
    errors_over_time: List[dict] = []
