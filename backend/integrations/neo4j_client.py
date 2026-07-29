"""
Neo4j client — manages the dependency graph.

Nodes: Agent, Model, Tool, DataSource
Edges: USES_MODEL, CALLS_TOOL, ACCESSES_DATA, DEPENDS_ON
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from backend.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Lazy-loaded driver
_driver = None


def get_driver():
    """Get or create the Neo4j driver singleton."""
    global _driver
    if _driver is None:
        try:
            from neo4j import GraphDatabase
            _driver = GraphDatabase.driver(
                settings.neo4j_uri,
                auth=(settings.neo4j_user, settings.neo4j_password),
            )
            logger.info("Neo4j driver connected to %s", settings.neo4j_uri)
        except Exception as e:
            logger.warning("Failed to connect to Neo4j: %s", e)
            _driver = None
    return _driver


def close_driver():
    """Close the Neo4j driver on shutdown."""
    global _driver
    if _driver:
        _driver.close()
        _driver = None


# ── Node Operations ──────────────────────────────


def upsert_agent_node(agent_id: str, name: str, metadata: Dict[str, Any] = None):
    """Create or update an Agent node in the graph."""
    driver = get_driver()
    if not driver:
        return
    meta = metadata or {}
    with driver.session() as session:
        session.run(
            """
            MERGE (a:Agent {id: $id})
            SET a.name = $name,
                a.status = $status,
                a.framework = $framework,
                a.team = $team,
                a.updated_at = datetime()
            """,
            id=agent_id,
            name=name,
            status=meta.get("status", "unknown"),
            framework=meta.get("framework", "custom"),
            team=meta.get("team", ""),
        )


def upsert_model_node(model_name: str):
    """Create or update a Model node."""
    driver = get_driver()
    if not driver:
        return
    with driver.session() as session:
        session.run(
            """
            MERGE (m:Model {name: $name})
            SET m.updated_at = datetime()
            """,
            name=model_name,
        )


def upsert_tool_node(tool_name: str, tool_type: str = "api"):
    """Create or update a Tool node."""
    driver = get_driver()
    if not driver:
        return
    with driver.session() as session:
        session.run(
            """
            MERGE (t:Tool {name: $name})
            SET t.type = $type, t.updated_at = datetime()
            """,
            name=tool_name,
            type=tool_type,
        )


def upsert_datasource_node(ds_name: str, ds_type: str = "database"):
    """Create or update a DataSource node."""
    driver = get_driver()
    if not driver:
        return
    with driver.session() as session:
        session.run(
            """
            MERGE (d:DataSource {name: $name})
            SET d.type = $type, d.updated_at = datetime()
            """,
            name=ds_name,
            type=ds_type,
        )


# ── Edge Operations ──────────────────────────────


def add_uses_model_edge(agent_id: str, model_name: str):
    """Agent → Model relationship."""
    driver = get_driver()
    if not driver:
        return
    with driver.session() as session:
        session.run(
            """
            MATCH (a:Agent {id: $agent_id})
            MERGE (m:Model {name: $model_name})
            MERGE (a)-[r:USES_MODEL]->(m)
            ON CREATE SET r.call_count = 1, r.created_at = datetime()
            ON MATCH SET r.call_count = r.call_count + 1
            SET r.last_used = datetime()
            """,
            agent_id=agent_id,
            model_name=model_name,
        )


def add_calls_tool_edge(agent_id: str, tool_name: str):
    """Agent → Tool relationship."""
    driver = get_driver()
    if not driver:
        return
    with driver.session() as session:
        session.run(
            """
            MATCH (a:Agent {id: $agent_id})
            MERGE (t:Tool {name: $tool_name})
            MERGE (a)-[r:CALLS_TOOL]->(t)
            ON CREATE SET r.call_count = 1, r.created_at = datetime()
            ON MATCH SET r.call_count = r.call_count + 1
            SET r.last_used = datetime()
            """,
            agent_id=agent_id,
            tool_name=tool_name,
        )


def add_accesses_data_edge(agent_id: str, datasource_name: str, action: str = "read"):
    """Agent → DataSource relationship."""
    driver = get_driver()
    if not driver:
        return
    with driver.session() as session:
        session.run(
            """
            MATCH (a:Agent {id: $agent_id})
            MERGE (d:DataSource {name: $ds_name})
            MERGE (a)-[r:ACCESSES_DATA]->(d)
            ON CREATE SET r.call_count = 1, r.action = $action, r.created_at = datetime()
            ON MATCH SET r.call_count = r.call_count + 1
            SET r.last_used = datetime(), r.action = $action
            """,
            agent_id=agent_id,
            ds_name=datasource_name,
            action=action,
        )


# ── Graph Queries ────────────────────────────────


def get_agent_subgraph(agent_id: str) -> Dict[str, Any]:
    """Get the dependency subgraph for a single agent."""
    driver = get_driver()
    if not driver:
        return {"nodes": [], "edges": []}

    with driver.session() as session:
        result = session.run(
            """
            MATCH (a:Agent {id: $agent_id})-[r]->(target)
            RETURN a, r, target, labels(target) as target_labels, type(r) as rel_type
            """,
            agent_id=agent_id,
        )

        nodes = {}
        edges = []

        for record in result:
            a = record["a"]
            target = record["target"]
            rel_type = record["rel_type"]
            target_labels = record["target_labels"]

            # Add agent node
            agent_key = f"agent-{a['id']}"
            if agent_key not in nodes:
                nodes[agent_key] = {
                    "id": agent_key,
                    "label": a.get("name", "Unknown"),
                    "type": "agent",
                    "status": a.get("status", "unknown"),
                    "metadata": dict(a),
                }

            # Add target node
            target_type = target_labels[0].lower() if target_labels else "unknown"
            target_key = f"{target_type}-{target.get('name', target.get('id', 'unknown'))}"
            if target_key not in nodes:
                nodes[target_key] = {
                    "id": target_key,
                    "label": target.get("name", "Unknown"),
                    "type": target_type,
                    "metadata": dict(target),
                }

            # Add edge
            r = record["r"]
            edges.append({
                "source": agent_key,
                "target": target_key,
                "relationship": rel_type,
                "weight": r.get("call_count", 1) if r else 1,
                "metadata": dict(r) if r else {},
            })

        return {
            "nodes": list(nodes.values()),
            "edges": edges,
        }


def get_full_graph(
    node_types: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Get the full dependency graph, optionally filtered by node types."""
    driver = get_driver()
    if not driver:
        return {"nodes": [], "edges": []}

    with driver.session() as session:
        result = session.run(
            """
            MATCH (source)-[r]->(target)
            RETURN source, r, target,
                   labels(source) as source_labels,
                   labels(target) as target_labels,
                   type(r) as rel_type
            LIMIT 500
            """
        )

        nodes = {}
        edges = []

        for record in result:
            source = record["source"]
            target = record["target"]
            rel_type = record["rel_type"]
            source_labels = record["source_labels"]
            target_labels = record["target_labels"]

            src_type = source_labels[0].lower() if source_labels else "unknown"
            tgt_type = target_labels[0].lower() if target_labels else "unknown"

            # Apply node type filter
            if node_types:
                types_lower = [t.lower() for t in node_types]
                if src_type not in types_lower and tgt_type not in types_lower:
                    continue

            src_key = f"{src_type}-{source.get('name', source.get('id', 'unknown'))}"
            tgt_key = f"{tgt_type}-{target.get('name', target.get('id', 'unknown'))}"

            if src_key not in nodes:
                nodes[src_key] = {
                    "id": src_key,
                    "label": source.get("name", "Unknown"),
                    "type": src_type,
                    "status": source.get("status"),
                    "metadata": {k: v for k, v in dict(source).items()
                                 if not k.startswith("_")},
                }
            if tgt_key not in nodes:
                nodes[tgt_key] = {
                    "id": tgt_key,
                    "label": target.get("name", "Unknown"),
                    "type": tgt_type,
                    "metadata": {k: v for k, v in dict(target).items()
                                 if not k.startswith("_")},
                }

            r = record["r"]
            edges.append({
                "source": src_key,
                "target": tgt_key,
                "relationship": rel_type,
                "weight": r.get("call_count", 1) if r else 1,
                "metadata": {},
            })

        return {
            "nodes": list(nodes.values()),
            "edges": edges,
        }


def update_graph_from_event(
    agent_id: str,
    agent_name: str,
    model: Optional[str],
    tool_calls: List[Dict[str, Any]],
    data_accessed: List[Dict[str, Any]],
):
    """Update the dependency graph based on a new event."""
    try:
        upsert_agent_node(agent_id, agent_name)

        if model:
            add_uses_model_edge(agent_id, model)

        for tc in tool_calls:
            tool_name = tc.get("tool", tc.get("name", ""))
            if tool_name:
                add_calls_tool_edge(agent_id, tool_name)

        for da in data_accessed:
            ds_name = da.get("source", da.get("name", ""))
            action = da.get("action", "read")
            if ds_name:
                add_accesses_data_edge(agent_id, ds_name, action)
    except Exception as e:
        logger.warning("Failed to update Neo4j graph: %s", e)
