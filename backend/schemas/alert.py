"""
Pydantic schemas for Alerts and Alert Rules.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from backend.models.alert import AlertMetric, AlertOperator, AlertSeverity, AlertStatus


class AlertRuleCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    metric: AlertMetric
    operator: AlertOperator = AlertOperator.gt
    threshold: float
    duration_minutes: int = 5
    severity: AlertSeverity = AlertSeverity.warning
    is_enabled: bool = True
    agent_ids: Optional[List[UUID]] = None    # null = all agents
    notify_channels: List[Dict[str, str]] = []
    suppress_minutes: int = 10
    auto_resolve_minutes: int = 60


class AlertRuleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    metric: Optional[AlertMetric] = None
    operator: Optional[AlertOperator] = None
    threshold: Optional[float] = None
    duration_minutes: Optional[int] = None
    severity: Optional[AlertSeverity] = None
    is_enabled: Optional[bool] = None
    agent_ids: Optional[List[UUID]] = None
    notify_channels: Optional[List[Dict[str, str]]] = None
    suppress_minutes: Optional[int] = None
    auto_resolve_minutes: Optional[int] = None


class AlertRuleOut(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    workspace_id: UUID
    metric: AlertMetric
    operator: AlertOperator
    threshold: float
    duration_minutes: int
    severity: AlertSeverity
    is_enabled: bool
    agent_ids: Optional[List[UUID]]
    notify_channels: List[Dict[str, str]]
    suppress_minutes: int
    auto_resolve_minutes: int
    created_at: datetime
    updated_at: Optional[datetime]

    model_config = {"from_attributes": True}


class AlertOut(BaseModel):
    id: UUID
    rule_id: Optional[UUID]
    agent_id: Optional[UUID]
    severity: AlertSeverity
    message: str
    details: Dict[str, Any]
    status: AlertStatus
    workspace_id: UUID
    triggered_at: datetime
    acknowledged_at: Optional[datetime]
    resolved_at: Optional[datetime]
    acknowledged_by: Optional[UUID]

    # Enriched
    agent_name: Optional[str] = None
    rule_name: Optional[str] = None

    model_config = {"from_attributes": True}


class AlertListOut(BaseModel):
    alerts: List[AlertOut]
    total: int
    page: int
    page_size: int
