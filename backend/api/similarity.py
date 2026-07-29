"""
Similarity API — detects overlapping/duplicate agents using Qdrant vector DB.
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.agent import Agent
from backend.models.user import User
from backend.integrations.qdrant_client import find_similar_agents, upsert_agent_embedding

router = APIRouter(prefix="/similarity", tags=["similarity"])


@router.get("/agent/{agent_id}")
async def get_similar_agents(
    agent_id: uuid.UUID,
    threshold: float = 0.85,
    limit: int = 5,
    current_user: User = Depends(get_current_user),
) -> Any:
    """Find other agents in the workspace that are highly similar to this one."""
    results = find_similar_agents(str(agent_id), threshold, limit)
    return {"similar_agents": results}


@router.post("/agent/{agent_id}/index")
async def index_agent(
    agent_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Trigger manual re-indexing of an agent into the vector database."""
    q = select(Agent).where(Agent.id == agent_id, Agent.workspace_id == current_user.workspace_id)
    agent = (await db.execute(q)).scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
        
    background_tasks.add_task(
        upsert_agent_embedding,
        agent_id=str(agent.id),
        name=agent.name,
        description=agent.description,
        tools=agent.tools_used,
        models=agent.models_used,
        framework=agent.framework.value if agent.framework else None,
    )
    
    return {"message": "Agent indexing triggered in background"}


@router.post("/index-all")
async def index_all_agents(
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Re-index all agents in the workspace. (Admin only in real app)"""
    
    async def _index_all():
        q = select(Agent).where(Agent.workspace_id == current_user.workspace_id)
        # Using a new session for the background task is better practice,
        # but for simplicity in MVP we'll just fetch all data now
        agents = (await db.execute(q)).scalars().all()
        for agent in agents:
            upsert_agent_embedding(
                agent_id=str(agent.id),
                name=agent.name,
                description=agent.description,
                tools=agent.tools_used,
                models=agent.models_used,
                framework=agent.framework.value if agent.framework else None,
            )
            
    # Normally we'd pass a session factory, but since we fetch upfront here...
    background_tasks.add_task(_index_all)
    
    return {"message": "Bulk indexing triggered in background"}
