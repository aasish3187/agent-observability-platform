"""
Pydantic schemas for dependency graph responses.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel


class GraphNode(BaseModel):
    id: str
    label: str
    type: str                          # "agent", "model", "tool", "datasource"
    status: Optional[str] = None       # health status for agents
    metadata: Dict[str, Any] = {}      # cost, calls, owner, etc.


class GraphEdge(BaseModel):
    source: str
    target: str
    relationship: str                  # "USES_MODEL", "CALLS_TOOL", "ACCESSES_DATA"
    weight: int = 1                    # number of calls
    metadata: Dict[str, Any] = {}


class GraphOut(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    total_nodes: int
    total_edges: int
