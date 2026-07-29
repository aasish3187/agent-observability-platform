"""
Alerts API — CRUD for alert rules and viewing/resolving triggered alerts.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.alert import Alert, AlertRule, AlertStatus
from backend.models.user import User
from backend.schemas.alert import (
    AlertListOut,
    AlertOut,
    AlertRuleCreate,
    AlertRuleOut,
    AlertRuleUpdate,
)

router = APIRouter(prefix="/alerts", tags=["alerts"])


# ── Alert Rules ──────────────────────────────────


@router.post("/rules", response_model=AlertRuleOut, status_code=status.HTTP_201_CREATED)
async def create_alert_rule(
    data: AlertRuleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Create a new alert rule."""
    rule = AlertRule(**data.model_dump(), workspace_id=current_user.workspace_id)
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule


@router.get("/rules", response_model=list[AlertRuleOut])
async def list_alert_rules(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """List all alert rules in the workspace."""
    q = select(AlertRule).where(AlertRule.workspace_id == current_user.workspace_id)
    rules = (await db.execute(q)).scalars().all()
    return rules


@router.patch("/rules/{rule_id}", response_model=AlertRuleOut)
async def update_alert_rule(
    rule_id: uuid.UUID,
    data: AlertRuleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Update an alert rule."""
    q = select(AlertRule).where(
        AlertRule.id == rule_id, AlertRule.workspace_id == current_user.workspace_id
    )
    rule = (await db.execute(q)).scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Alert rule not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(rule, key, value)

    await db.commit()
    await db.refresh(rule)
    return rule


@router.delete("/rules/{rule_id}")
async def delete_alert_rule(
    rule_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    """Delete an alert rule."""
    q = select(AlertRule).where(
        AlertRule.id == rule_id, AlertRule.workspace_id == current_user.workspace_id
    )
    rule = (await db.execute(q)).scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Alert rule not found")

    await db.delete(rule)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ── Alerts ───────────────────────────────────────


@router.get("", response_model=AlertListOut)
async def list_alerts(
    alert_status: AlertStatus = None,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """List triggered alerts."""
    conditions = [Alert.workspace_id == current_user.workspace_id]
    if alert_status:
        conditions.append(Alert.status == alert_status)

    count_q = select(func.count(Alert.id)).where(*conditions)
    total = (await db.execute(count_q)).scalar() or 0

    q = (
        select(Alert)
        .where(*conditions)
        .order_by(Alert.triggered_at.desc())
        .offset(skip)
        .limit(limit)
        .options(selectinload(Alert.agent), selectinload(Alert.rule))
    )
    alerts = (await db.execute(q)).scalars().all()

    out = []
    for a in alerts:
        obj = AlertOut.model_validate(a)
        obj.agent_name = a.agent.name if a.agent else None
        obj.rule_name = a.rule.name if a.rule else None
        out.append(obj)

    return {
        "alerts": out,
        "total": total,
        "page": (skip // limit) + 1,
        "page_size": limit,
    }


@router.post("/{alert_id}/acknowledge", response_model=AlertOut)
async def acknowledge_alert(
    alert_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Mark an alert as acknowledged."""
    q = select(Alert).where(
        Alert.id == alert_id, Alert.workspace_id == current_user.workspace_id
    ).options(selectinload(Alert.agent), selectinload(Alert.rule))
    alert = (await db.execute(q)).scalar_one_or_none()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
        
    if alert.status == AlertStatus.active:
        alert.status = AlertStatus.acknowledged
        alert.acknowledged_at = datetime.now(timezone.utc)
        alert.acknowledged_by = current_user.id
        await db.commit()
        await db.refresh(alert)
        
    obj = AlertOut.model_validate(alert)
    obj.agent_name = alert.agent.name if alert.agent else None
    obj.rule_name = alert.rule.name if alert.rule else None
    return obj


@router.post("/{alert_id}/resolve", response_model=AlertOut)
async def resolve_alert(
    alert_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Mark an alert as resolved."""
    q = select(Alert).where(
        Alert.id == alert_id, Alert.workspace_id == current_user.workspace_id
    ).options(selectinload(Alert.agent), selectinload(Alert.rule))
    alert = (await db.execute(q)).scalar_one_or_none()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
        
    if alert.status in [AlertStatus.active, AlertStatus.acknowledged]:
        alert.status = AlertStatus.resolved
        alert.resolved_at = datetime.now(timezone.utc)
        await db.commit()
        await db.refresh(alert)
        
    obj = AlertOut.model_validate(alert)
    obj.agent_name = alert.agent.name if alert.agent else None
    obj.rule_name = alert.rule.name if alert.rule else None
    return obj
