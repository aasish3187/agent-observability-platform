"""
Global Search API — searches across agents, policies, tools, and events.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.agent import Agent
from backend.models.policy import Policy
from backend.models.user import User

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
async def global_search(
    q: str = Query(..., min_length=2),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Search across agents and policies (MVP implementation)."""
    ws_id = current_user.workspace_id
    search_term = f"%{q}%"

    # Search Agents
    agents_q = (
        select(Agent.id, Agent.name, Agent.description)
        .where(
            Agent.workspace_id == ws_id,
            Agent.name.ilike(search_term)
        )
        .limit(5)
    )
    agents = [{"id": str(r.id), "name": r.name, "type": "agent"} for r in await db.execute(agents_q)]

    # Search Policies
    policies_q = (
        select(Policy.id, Policy.name)
        .where(
            Policy.workspace_id == ws_id,
            Policy.name.ilike(search_term)
        )
        .limit(5)
    )
    policies = [{"id": str(r.id), "name": r.name, "type": "policy"} for r in await db.execute(policies_q)]

    # Combine and sort
    results = agents + policies
    return {"results": results}
