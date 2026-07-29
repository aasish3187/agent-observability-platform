"""
Agents API — CRUD, metrics, and list operations.
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy import func, select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.agent import Agent
from backend.models.user import User
from backend.schemas.agent import (
    AgentCreate,
    AgentListOut,
    AgentOut,
    AgentUpdate,
)

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("", response_model=AgentOut, status_code=status.HTTP_201_CREATED)
async def create_agent(
    data: AgentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Register a new AI agent."""
    agent = Agent(
        **data.model_dump(),
        owner_id=current_user.id,
        workspace_id=current_user.workspace_id,
    )
    db.add(agent)
    await db.commit()
    await db.refresh(agent)
    return agent


@router.get("", response_model=AgentListOut)
async def list_agents(
    skip: int = 0,
    limit: int = 50,
    search: str = "",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """List agents in the workspace."""
    conditions = [Agent.workspace_id == current_user.workspace_id]
    if search:
        conditions.append(Agent.name.ilike(f"%{search}%"))

    count_q = select(func.count(Agent.id)).where(*conditions)
    total = (await db.execute(count_q)).scalar() or 0

    q = (
        select(Agent)
        .where(*conditions)
        .order_by(Agent.created_at.desc())
        .offset(skip)
        .limit(limit)
        .options(selectinload(Agent.owner), selectinload(Agent.team), selectinload(Agent.policy))
    )
    agents = (await db.execute(q)).scalars().all()

    # Enrich
    out = []
    for a in agents:
        obj = AgentOut.model_validate(a)
        obj.owner_name = a.owner.full_name if a.owner else None
        obj.team_name = a.team.name if a.team else None
        obj.policy_name = a.policy.name if a.policy else None
        out.append(obj)

    return {
        "agents": out,
        "total": total,
        "page": (skip // limit) + 1,
        "page_size": limit,
    }


@router.get("/{agent_id}", response_model=AgentOut)
async def get_agent(
    agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Get a specific agent."""
    q = (
        select(Agent)
        .where(Agent.id == agent_id, Agent.workspace_id == current_user.workspace_id)
        .options(selectinload(Agent.owner), selectinload(Agent.team), selectinload(Agent.policy))
    )
    agent = (await db.execute(q)).scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    obj = AgentOut.model_validate(agent)
    obj.owner_name = agent.owner.full_name if agent.owner else None
    obj.team_name = agent.team.name if agent.team else None
    obj.policy_name = agent.policy.name if agent.policy else None
    return obj


@router.patch("/{agent_id}", response_model=AgentOut)
async def update_agent(
    agent_id: uuid.UUID,
    data: AgentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Update an agent."""
    q = (
        select(Agent)
        .where(Agent.id == agent_id, Agent.workspace_id == current_user.workspace_id)
        .options(selectinload(Agent.owner), selectinload(Agent.team), selectinload(Agent.policy))
    )
    agent = (await db.execute(q)).scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(agent, key, value)

    await db.commit()
    await db.refresh(agent)

    obj = AgentOut.model_validate(agent)
    obj.owner_name = agent.owner.full_name if agent.owner else None
    obj.team_name = agent.team.name if agent.team else None
    obj.policy_name = agent.policy.name if agent.policy else None
    return obj


@router.delete("/{agent_id}")
async def delete_agent(
    agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    """Delete an agent."""
    q = select(Agent).where(Agent.id == agent_id, Agent.workspace_id == current_user.workspace_id)
    agent = (await db.execute(q)).scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    await db.delete(agent)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
