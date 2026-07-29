"""
Cost API — aggregates cost records and runs optimization forecasts.
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.cost import CostRecord
from backend.models.agent import Agent
from backend.models.user import User
from backend.schemas.cost import CostOverview, CostByModel, CostRecommendation
from backend.services.cost_engine import get_optimization_recommendations

router = APIRouter(prefix="/cost", tags=["cost"])


@router.get("/overview", response_model=CostOverview)
async def get_cost_overview(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Get high-level cost metrics."""
    ws_id = current_user.workspace_id
    
    # Total cost
    q = select(func.sum(CostRecord.computed_cost)).where(CostRecord.workspace_id == ws_id)
    total_cost = float((await db.execute(q)).scalar() or 0)
    
    return CostOverview(
        total_cost=total_cost,
        daily_avg=total_cost / 30 if total_cost > 0 else 0,
        peak_day=None,
        peak_cost=0,
        change_percent=0.0
    )


@router.get("/by-model")
async def get_cost_by_model(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Aggregate cost by AI model."""
    q = (
        select(
            CostRecord.model, 
            func.sum(CostRecord.computed_cost).label("total_cost"),
            func.sum(CostRecord.tokens_in + CostRecord.tokens_out).label("total_tokens")
        )
        .where(CostRecord.workspace_id == current_user.workspace_id)
        .group_by(CostRecord.model)
    )
    results = await db.execute(q)
    
    items = []
    total = 0.0
    for row in results:
        cost = float(row.total_cost or 0)
        total += cost
        items.append({
            "model_name": row.model or "unknown",
            "total_cost": cost,
            "token_count": row.total_tokens or 0,
        })
        
    for item in items:
        item["percentage"] = (item["total_cost"] / total * 100) if total > 0 else 0
        
    return sorted(items, key=lambda x: x["total_cost"], reverse=True)


@router.get("/recommendations")
async def get_recommendations(
    agent_id: uuid.UUID = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Get cost optimization recommendations (e.g. switch to cheaper model)."""
    # If agent_id provided, get for one agent, else get for top 5 most expensive agents
    agents_to_check = []
    
    if agent_id:
        agents_to_check.append(agent_id)
    else:
        q = (
            select(CostRecord.agent_id)
            .where(CostRecord.workspace_id == current_user.workspace_id)
            .group_by(CostRecord.agent_id)
            .order_by(func.sum(CostRecord.computed_cost).desc())
            .limit(5)
        )
        results = await db.execute(q)
        agents_to_check = [r for r in results.scalars().all()]
        
    all_recs = []
    for aid in agents_to_check:
        recs = await get_optimization_recommendations(db, aid, current_user.workspace_id)
        
        # Hydrate agent name
        agent_name = "Unknown"
        agent = (await db.execute(select(Agent.name).where(Agent.id == aid))).scalar()
        if agent:
            agent_name = agent
            
        for r in recs:
            r["agent_id"] = aid
            r["agent_name"] = agent_name
            all_recs.append(r)
            
    return all_recs
