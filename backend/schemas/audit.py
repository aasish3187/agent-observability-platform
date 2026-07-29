"""
Pydantic schemas for Audit trail.
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel

from backend.models.audit import AuditActionType, AuditStatus


class AuditRecordOut(BaseModel):
    id: UUID
    event_id: Optional[UUID]
    agent_id: Optional[UUID]
    workspace_id: UUID
    action_type: AuditActionType
    resource: Optional[str]
    status: AuditStatus
    redacted_input: Optional[str]
    redacted_output: Optional[str]
    user_id: Optional[UUID]
    timestamp: datetime

    # Enriched
    agent_name: Optional[str] = None
    user_name: Optional[str] = None

    model_config = {"from_attributes": True}


class AuditListOut(BaseModel):
    records: List[AuditRecordOut]
    total: int
    page: int
    page_size: int
