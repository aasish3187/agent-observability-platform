"""
Policies API — CRUD and data access matrices.
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.policy import Policy
from backend.models.agent import Agent
from backend.models.user import User
from backend.schemas.policy import (
    AccessMatrixOut,
    PolicyCreate,
    PolicyOut,
    PolicyUpdate,
)

router = APIRouter(prefix="/policies", tags=["policies"])


@router.post("", response_model=PolicyOut, status_code=status.HTTP_201_CREATED)
async def create_policy(
    data: PolicyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Create a new security policy."""
    policy = Policy(
        **data.model_dump(),
        created_by=current_user.id,
        workspace_id=current_user.workspace_id,
    )
    db.add(policy)
    await db.commit()
    await db.refresh(policy)
    
    out = PolicyOut.model_validate(policy)
    out.agent_count = 0
    return out


@router.get("", response_model=dict)
async def list_policies(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """List policies with agent counts."""
    q = (
        select(Policy, func.count(Agent.id).label("agent_count"))
        .outerjoin(Agent, Agent.policy_id == Policy.id)
        .where(Policy.workspace_id == current_user.workspace_id)
        .group_by(Policy.id)
        .order_by(Policy.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    results = await db.execute(q)
    
    policies = []
    for policy, count in results:
        obj = PolicyOut.model_validate(policy)
        obj.agent_count = count
        policies.append(obj)
        
    return {
        "policies": policies,
        "total": len(policies),  # Simplified
    }


@router.get("/matrix", response_model=AccessMatrixOut)
async def get_access_matrix(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Get Agent vs DataSource access matrix based on assigned policies."""
    q = (
        select(Agent, Policy)
        .join(Policy, Agent.policy_id == Policy.id)
        .where(Agent.workspace_id == current_user.workspace_id)
    )
    results = await db.execute(q)
    
    matrix = []
    agents_set = set()
    ds_set = set()
    
    for agent, policy in results:
        agents_set.add(agent.name)
        if not policy.allowed_data_sources:
            continue
            
        for ds in policy.allowed_data_sources:
            ds_name = ds.get("name", "Unknown")
            ds_set.add(ds_name)
            matrix.append({
                "agent_id": agent.id,
                "agent_name": agent.name,
                "data_source": ds_name,
                "access_level": ds.get("access_level", "read_write")
            })
            
    return {
        "matrix": matrix,
        "agents": sorted(list(agents_set)),
        "data_sources": sorted(list(ds_set))
    }


@router.patch("/{policy_id}", response_model=PolicyOut)
async def update_policy(
    policy_id: uuid.UUID,
    data: PolicyUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    q = select(Policy).where(Policy.id == policy_id, Policy.workspace_id == current_user.workspace_id)
    policy = (await db.execute(q)).scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(policy, key, value)

    await db.commit()
    await db.refresh(policy)
    return PolicyOut.model_validate(policy)


@router.delete("/{policy_id}")
async def delete_policy(
    policy_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    """Delete a policy."""
    q = select(Policy).where(Policy.id == policy_id, Policy.workspace_id == current_user.workspace_id)
    policy = (await db.execute(q)).scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")

    await db.delete(policy)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
