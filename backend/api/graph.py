"""
Graph API — visualizes agent dependencies via Neo4j.
"""

from __future__ import annotations

import uuid
from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.user import User
from backend.schemas.graph import GraphOut
from backend.integrations.neo4j_client import get_agent_subgraph, get_full_graph

router = APIRouter(prefix="/graph", tags=["graph"])


@router.get("", response_model=GraphOut)
async def get_workspace_graph(
    node_types: Optional[List[str]] = Query(None),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Get the full dependency graph for the workspace."""
    # In a multi-tenant setup, Neo4j queries should be scoped by workspace_id.
    # For MVP, we assume the graph is filtered at the application layer or dedicated DB.
    graph_data = get_full_graph(node_types=node_types)
    
    return {
        "nodes": graph_data.get("nodes", []),
        "edges": graph_data.get("edges", []),
        "total_nodes": len(graph_data.get("nodes", [])),
        "total_edges": len(graph_data.get("edges", [])),
    }


@router.get("/agent/{agent_id}", response_model=GraphOut)
async def get_single_agent_graph(
    agent_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
) -> Any:
    """Get the subgraph showing what a specific agent uses."""
    graph_data = get_agent_subgraph(str(agent_id))
    
    return {
        "nodes": graph_data.get("nodes", []),
        "edges": graph_data.get("edges", []),
        "total_nodes": len(graph_data.get("nodes", [])),
        "total_edges": len(graph_data.get("edges", [])),
    }
