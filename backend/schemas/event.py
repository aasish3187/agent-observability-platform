"""
Pydantic schemas for Event ingestion and querying.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from backend.models.event import EventStatus


class EventCreate(BaseModel):
    """Payload sent by the SDK on each agent invocation."""
    agent_id: UUID
    model: Optional[str] = None
    tokens_in: int = 0
    tokens_out: int = 0
    latency_ms: int = 0
    tool_calls: List[Dict[str, Any]] = []       # [{"tool": "CRM", "action": "read"}]
    data_accessed: List[Dict[str, Any]] = []     # [{"source": "Payroll DB", "action": "read"}]
    status: EventStatus = EventStatus.success
    error_message: Optional[str] = None


class EventOut(BaseModel):
    id: UUID
    agent_id: UUID
    timestamp: datetime
    model: Optional[str]
    tokens_in: int
    tokens_out: int
    cost: float
    latency_ms: int
    tool_calls: List[Dict[str, Any]]
    data_accessed: List[Dict[str, Any]]
    status: EventStatus
    error_message: Optional[str]
    flagged_reason: Optional[str]
    created_at: datetime

    # Enriched
    agent_name: Optional[str] = None

    model_config = {"from_attributes": True}


class EventListOut(BaseModel):
    events: List[EventOut]
    total: int
    page: int
    page_size: int
