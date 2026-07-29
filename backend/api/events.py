"""
Events API — high-volume ingestion and querying.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.core.dependencies import get_current_user, get_current_user_or_api_key
from backend.core.websocket_manager import ws_manager
from backend.database import get_db
from backend.integrations.neo4j_client import update_graph_from_event
from backend.models.agent import Agent
from backend.models.audit import AuditActionType
from backend.models.cost import CostRecord
from backend.models.event import Event, EventStatus
from backend.models.user import User
from backend.schemas.event import EventCreate, EventListOut, EventOut
from backend.services.alert_service import evaluate_rules_for_event
from backend.services.audit_service import log_action
from backend.services.cost_engine import compute_cost
from backend.services.policy_engine import check_event_against_policy

router = APIRouter(prefix="/events", tags=["events"])


@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED)
async def ingest_event(
    data: EventCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Any = Depends(get_current_user_or_api_key),
) -> Any:
    """
    Ingest a new event from an agent (called via Python SDK).
    Critical Path: Policy Check -> Cost -> Graph -> Alerts -> Audit -> WS Broadcast.
    """
    # 1. Fetch Agent and Policy
    q = select(Agent).where(
        Agent.id == data.agent_id, Agent.workspace_id == current_user.workspace_id
    ).options(selectinload(Agent.policy))
    agent = (await db.execute(q)).scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    agent.last_active_at = datetime.now(timezone.utc)

    # 2. Policy Enforcement
    policy_res = check_event_against_policy(
        agent.policy, data.data_accessed, data.tool_calls, data.model
    )
    
    event_status = data.status
    flagged_reason = None
    if not policy_res.allowed:
        flagged_reason = policy_res.violation_summary
        if policy_res.shadow_only:
            # Shadow mode: log the violation, but don't block the event
            pass
        else:
            event_status = EventStatus.blocked

    # 3. Cost Computation
    cost = compute_cost(data.model, data.tokens_in, data.tokens_out)

    # 4. Create Event
    event = Event(
        **data.model_dump(exclude={"status", "error_message"}),
        status=event_status,
        error_message=data.error_message if event_status == EventStatus.error else None,
        cost=cost,
        flagged_reason=flagged_reason,
        workspace_id=current_user.workspace_id,
    )
    db.add(event)
    await db.flush()  # to get event.id

    # 5. Create Cost Record
    if cost > 0:
        cr = CostRecord(
            agent_id=agent.id,
            event_id=event.id,
            model=data.model,
            tokens_in=data.tokens_in,
            tokens_out=data.tokens_out,
            computed_cost=cost,
            workspace_id=current_user.workspace_id,
        )
        db.add(cr)

    # 6. Audit Trail
    if not policy_res.allowed:
        await log_action(
            db,
            workspace_id=current_user.workspace_id,
            agent_id=agent.id,
            event_id=event.id,
            action_type=AuditActionType.policy_violation,
            status="denied",
            resource=flagged_reason,
            user_id=current_user.id,
        )
    else:
        await log_action(
            db,
            workspace_id=current_user.workspace_id,
            agent_id=agent.id,
            event_id=event.id,
            action_type=AuditActionType.agent_call,
            status="allowed",
            user_id=current_user.id,
        )

    # 7. Evaluate Alerts
    triggered_alerts = await evaluate_rules_for_event(db, event, str(current_user.workspace_id))

    await db.commit()
    await db.refresh(event)

    # 8. Async Post-processing: Graph updates & WebSocket Broadcasts
    try:
        update_graph_from_event(
            str(agent.id), agent.name, data.model, data.tool_calls, data.data_accessed
        )
        
        event_out = EventOut.model_validate(event)
        event_out.agent_name = agent.name
        
        await ws_manager.broadcast_event(str(current_user.workspace_id), event_out.model_dump(mode="json"))
        
        for alert in triggered_alerts:
            await ws_manager.broadcast_alert(
                str(current_user.workspace_id), 
                {"id": str(alert.id), "message": alert.message, "severity": alert.severity}
            )
    except Exception as e:
        # Don't fail the API request if background tasks fail
        pass

    out = EventOut.model_validate(event)
    out.agent_name = agent.name
    return out


@router.get("", response_model=EventListOut)
async def list_events(
    agent_id: uuid.UUID = None,
    status: EventStatus = None,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Query recent events."""
    conditions = [Event.workspace_id == current_user.workspace_id]
    if agent_id:
        conditions.append(Event.agent_id == agent_id)
    if status:
        conditions.append(Event.status == status)

    count_q = select(func.count(Event.id)).where(*conditions)
    total = (await db.execute(count_q)).scalar() or 0

    q = (
        select(Event)
        .where(*conditions)
        .order_by(Event.timestamp.desc())
        .offset(skip)
        .limit(limit)
        .options(selectinload(Event.agent))
    )
    events = (await db.execute(q)).scalars().all()

    out = []
    for e in events:
        obj = EventOut.model_validate(e)
        obj.agent_name = e.agent.name if e.agent else None
        out.append(obj)

    return {
        "events": out,
        "total": total,
        "page": (skip // limit) + 1,
        "page_size": limit,
    }
