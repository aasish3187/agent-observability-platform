"""
Dashboard API — aggregated metrics for the overview screen.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.agent import Agent, AgentStatus
from backend.models.event import Event, EventStatus
from backend.models.user import User

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/metrics")
async def get_dashboard_metrics(
    period: str = "7d",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Get high-level aggregated metrics for the dashboard."""
    
    days = 7
    if period == "24h":
        days = 1
    elif period == "30d":
        days = 30
        
    start_time = datetime.now(timezone.utc) - timedelta(days=days)
    ws_id = current_user.workspace_id

    # 1. Total Agents (Active)
    agents_count_q = select(func.count(Agent.id)).where(
        Agent.workspace_id == ws_id,
        Agent.status != AgentStatus.failed
    )
    total_agents = (await db.execute(agents_count_q)).scalar() or 0

    # 2. Total Invocations
    events_count_q = select(func.count(Event.id)).where(
        Event.workspace_id == ws_id,
        Event.timestamp >= start_time
    )
    total_invocations = (await db.execute(events_count_q)).scalar() or 0

    # 3. Blocked Actions (Policy Violations)
    blocked_count_q = select(func.count(Event.id)).where(
        Event.workspace_id == ws_id,
        Event.timestamp >= start_time,
        Event.status == EventStatus.blocked
    )
    blocked_actions = (await db.execute(blocked_count_q)).scalar() or 0

    # 4. Total Cost
    cost_q = select(func.sum(Event.cost)).where(
        Event.workspace_id == ws_id,
        Event.timestamp >= start_time
    )
    total_cost = float((await db.execute(cost_q)).scalar() or 0)

    # 5. Activity Timeline (group by day/hour depending on period)
    # Note: SQLite/Postgres date truncation syntax varies, simplified here
    timeline_q = (
        select(
            func.date_trunc('day', Event.timestamp).label("date"),
            func.count(Event.id).label("count")
        )
        .where(
            Event.workspace_id == ws_id,
            Event.timestamp >= start_time
        )
        .group_by("date")
        .order_by("date")
    )
    timeline_res = await db.execute(timeline_q)
    activity_timeline = [
        {"date": row.date.isoformat(), "count": row.count} 
        for row in timeline_res
    ]

    return {
        "metrics": {
            "total_agents": total_agents,
            "total_invocations": total_invocations,
            "blocked_actions": blocked_actions,
            "total_cost": round(total_cost, 2),
        },
        "charts": {
            "activity_timeline": activity_timeline
        }
    }
