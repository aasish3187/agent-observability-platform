"""
Alert Service — evaluates alert rules against incoming events,
creates alert instances, and dispatches notifications.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.alert import Alert, AlertRule, AlertSeverity, AlertStatus
from backend.models.event import Event, EventStatus


async def evaluate_rules_for_event(
    db: AsyncSession,
    event: Event,
    workspace_id: str,
) -> List[Alert]:
    """
    After an event is ingested, check all enabled alert rules
    and create Alert instances if thresholds are breached.
    """
    result = await db.execute(
        select(AlertRule).where(
            AlertRule.workspace_id == workspace_id,
            AlertRule.is_enabled == True,
        )
    )
    rules = result.scalars().all()
    triggered_alerts: List[Alert] = []

    for rule in rules:
        # Check if rule applies to this agent
        if rule.agent_ids and str(event.agent_id) not in [str(a) for a in rule.agent_ids]:
            continue

        should_trigger = False
        message = ""
        details: Dict[str, Any] = {}

        if rule.metric.value == "error_rate":
            should_trigger, message, details = await _check_error_rate(
                db, event.agent_id, rule, workspace_id
            )

        elif rule.metric.value == "latency":
            should_trigger, message, details = await _check_latency(
                db, event.agent_id, event, rule
            )

        elif rule.metric.value == "cost":
            should_trigger, message, details = await _check_cost(
                db, event.agent_id, rule, workspace_id
            )

        elif rule.metric.value == "policy_violation":
            if event.status == EventStatus.blocked:
                should_trigger = True
                message = (
                    f"Policy violation by agent: {event.flagged_reason or 'Unknown'}"
                )
                details = {
                    "event_id": str(event.id),
                    "flagged_reason": event.flagged_reason,
                }

        if should_trigger:
            # Check suppression (don't re-trigger within suppress_minutes)
            recent = await db.execute(
                select(Alert).where(
                    Alert.rule_id == rule.id,
                    Alert.agent_id == event.agent_id,
                    Alert.triggered_at > datetime.now(timezone.utc) - timedelta(
                        minutes=rule.suppress_minutes
                    ),
                )
            )
            if recent.scalar_one_or_none() is not None:
                continue  # Suppressed

            alert = Alert(
                id=uuid.uuid4(),
                rule_id=rule.id,
                agent_id=event.agent_id,
                severity=rule.severity,
                message=message,
                details=details,
                status=AlertStatus.active,
                workspace_id=workspace_id,
                triggered_at=datetime.now(timezone.utc),
            )
            db.add(alert)
            triggered_alerts.append(alert)

    return triggered_alerts


async def _check_error_rate(
    db: AsyncSession, agent_id, rule: AlertRule, workspace_id: str
) -> tuple:
    """Check if error rate exceeds threshold over the duration window."""
    window_start = datetime.now(timezone.utc) - timedelta(minutes=rule.duration_minutes)

    total_result = await db.execute(
        select(func.count(Event.id)).where(
            Event.agent_id == agent_id,
            Event.timestamp >= window_start,
        )
    )
    total_calls = total_result.scalar() or 0

    if total_calls < 5:  # Not enough data
        return False, "", {}

    error_result = await db.execute(
        select(func.count(Event.id)).where(
            Event.agent_id == agent_id,
            Event.timestamp >= window_start,
            Event.status == EventStatus.error,
        )
    )
    error_count = error_result.scalar() or 0
    error_rate = (error_count / total_calls) * 100

    if _compare(error_rate, rule.operator.value, rule.threshold):
        return (
            True,
            f"Error rate spiked to {error_rate:.1f}% (threshold: {rule.threshold}%)",
            {
                "error_rate": error_rate,
                "total_calls": total_calls,
                "error_count": error_count,
                "window_minutes": rule.duration_minutes,
            },
        )
    return False, "", {}


async def _check_latency(
    db: AsyncSession, agent_id, event: Event, rule: AlertRule
) -> tuple:
    """Check if latency exceeds threshold."""
    if _compare(event.latency_ms, rule.operator.value, rule.threshold):
        return (
            True,
            f"Latency spiked to {event.latency_ms}ms (threshold: {rule.threshold}ms)",
            {
                "latency_ms": event.latency_ms,
                "threshold_ms": rule.threshold,
            },
        )
    return False, "", {}


async def _check_cost(
    db: AsyncSession, agent_id, rule: AlertRule, workspace_id: str
) -> tuple:
    """Check if monthly cost exceeds threshold."""
    month_start = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0)

    cost_result = await db.execute(
        select(func.sum(Event.cost)).where(
            Event.agent_id == agent_id,
            Event.timestamp >= month_start,
        )
    )
    total_cost = float(cost_result.scalar() or 0)

    if _compare(total_cost, rule.operator.value, rule.threshold):
        return (
            True,
            f"Monthly cost reached ${total_cost:.2f} (threshold: ${rule.threshold:.2f})",
            {
                "total_cost": total_cost,
                "threshold": rule.threshold,
            },
        )
    return False, "", {}


def _compare(value: float, operator: str, threshold: float) -> bool:
    if operator == "gt":
        return value > threshold
    elif operator == "lt":
        return value < threshold
    elif operator == "eq":
        return abs(value - threshold) < 0.001
    return False
