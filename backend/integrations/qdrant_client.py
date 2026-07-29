"""
Qdrant client — manages vector embeddings for agent similarity detection.

Uses sentence-transformers (all-MiniLM-L6-v2) for local embedding generation
and Qdrant for vector storage and similarity search.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from backend.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Lazy-loaded clients
_qdrant_client = None
_embedding_model = None

COLLECTION_NAME = settings.qdrant_collection
VECTOR_DIM = settings.embedding_dimension


def get_qdrant():
    """Get or create the Qdrant client singleton."""
    global _qdrant_client
    if _qdrant_client is None:
        try:
            from qdrant_client import QdrantClient
            _qdrant_client = QdrantClient(
                host=settings.qdrant_host,
                port=settings.qdrant_port,
            )
            _ensure_collection()
            logger.info(
                "Qdrant connected to %s:%s", settings.qdrant_host, settings.qdrant_port
            )
        except Exception as e:
            logger.warning("Failed to connect to Qdrant: %s", e)
            _qdrant_client = None
    return _qdrant_client


def _ensure_collection():
    """Create the agent_embeddings collection if it doesn't exist."""
    client = _qdrant_client
    if not client:
        return
    try:
        from qdrant_client.models import Distance, VectorParams
        collections = client.get_collections().collections
        if not any(c.name == COLLECTION_NAME for c in collections):
            client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=VECTOR_DIM,
                    distance=Distance.COSINE,
                ),
            )
            logger.info("Created Qdrant collection: %s", COLLECTION_NAME)
    except Exception as e:
        logger.warning("Failed to ensure Qdrant collection: %s", e)


def get_embedding_model():
    """Lazy-load the sentence-transformers model."""
    global _embedding_model
    if _embedding_model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _embedding_model = SentenceTransformer(settings.embedding_model)
            logger.info("Loaded embedding model: %s", settings.embedding_model)
        except Exception as e:
            logger.warning("Failed to load embedding model: %s", e)
            _embedding_model = None
    return _embedding_model


def embed_text(text: str) -> Optional[List[float]]:
    """Generate embedding vector for a text string."""
    model = get_embedding_model()
    if not model:
        return None
    try:
        vector = model.encode(text).tolist()
        return vector
    except Exception as e:
        logger.warning("Failed to generate embedding: %s", e)
        return None


def build_agent_text(
    name: str,
    description: Optional[str] = None,
    tools: Optional[List[str]] = None,
    models: Optional[List[str]] = None,
    framework: Optional[str] = None,
) -> str:
    """Build a composite text representation of an agent for embedding."""
    parts = [f"Agent: {name}"]
    if description:
        parts.append(f"Description: {description}")
    if framework:
        parts.append(f"Framework: {framework}")
    if models:
        parts.append(f"Models: {', '.join(models)}")
    if tools:
        parts.append(f"Tools: {', '.join(tools)}")
    return ". ".join(parts)


def upsert_agent_embedding(
    agent_id: str,
    name: str,
    description: Optional[str] = None,
    tools: Optional[List[str]] = None,
    models: Optional[List[str]] = None,
    framework: Optional[str] = None,
) -> bool:
    """Generate embedding for an agent and store/update in Qdrant."""
    client = get_qdrant()
    if not client:
        return False

    text = build_agent_text(name, description, tools, models, framework)
    vector = embed_text(text)
    if vector is None:
        return False

    try:
        from qdrant_client.models import PointStruct
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=[
                PointStruct(
                    id=agent_id.replace("-", "")[:32],  # Qdrant needs string or int id
                    vector=vector,
                    payload={
                        "agent_id": agent_id,
                        "name": name,
                        "description": description or "",
                        "tools": tools or [],
                        "models": models or [],
                        "framework": framework or "",
                    },
                )
            ],
        )
        return True
    except Exception as e:
        logger.warning("Failed to upsert embedding in Qdrant: %s", e)
        return False


def find_similar_agents(
    agent_id: str,
    threshold: float = 0.85,
    limit: int = 10,
) -> List[Dict[str, Any]]:
    """
    Find agents similar to the given agent_id.
    Returns list of {agent_id, name, score, ...} sorted by similarity.
    """
    client = get_qdrant()
    if not client:
        return []

    try:
        # Get the vector for this agent
        point_id = agent_id.replace("-", "")[:32]

        # Retrieve the point first
        points = client.retrieve(
            collection_name=COLLECTION_NAME,
            ids=[point_id],
            with_vectors=True,
        )
        if not points:
            return []

        query_vector = points[0].vector

        # Search for similar
        results = client.search(
            collection_name=COLLECTION_NAME,
            query_vector=query_vector,
            limit=limit + 1,  # +1 to exclude self
            score_threshold=threshold,
        )

        similar = []
        for hit in results:
            payload = hit.payload or {}
            # Skip self
            if payload.get("agent_id") == agent_id:
                continue
            similar.append({
                "agent_id": payload.get("agent_id", ""),
                "name": payload.get("name", "Unknown"),
                "score": round(hit.score, 4),
                "description": payload.get("description", ""),
                "tools": payload.get("tools", []),
                "models": payload.get("models", []),
            })

        return similar[:limit]
    except Exception as e:
        logger.warning("Failed to search similar agents: %s", e)
        return []


def search_by_text(
    query: str,
    limit: int = 10,
    threshold: float = 0.5,
) -> List[Dict[str, Any]]:
    """Free-text search for similar agents."""
    client = get_qdrant()
    if not client:
        return []

    vector = embed_text(query)
    if vector is None:
        return []

    try:
        results = client.search(
            collection_name=COLLECTION_NAME,
            query_vector=vector,
            limit=limit,
            score_threshold=threshold,
        )

        return [
            {
                "agent_id": (hit.payload or {}).get("agent_id", ""),
                "name": (hit.payload or {}).get("name", "Unknown"),
                "score": round(hit.score, 4),
                "description": (hit.payload or {}).get("description", ""),
                "tools": (hit.payload or {}).get("tools", []),
                "models": (hit.payload or {}).get("models", []),
            }
            for hit in results
        ]
    except Exception as e:
        logger.warning("Failed text search in Qdrant: %s", e)
        return []


def close_qdrant():
    """Close the Qdrant client on shutdown."""
    global _qdrant_client, _embedding_model
    _qdrant_client = None
    _embedding_model = None
