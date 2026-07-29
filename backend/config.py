"""
Agent Genome — Application Configuration

Loads settings from environment variables / .env file using Pydantic BaseSettings.
"""

from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────
    app_name: str = "Agent Genome"
    app_version: str = "0.1.0"
    debug: bool = False
    environment: str = "development"

    # ── CORS ──────────────────────────────────────
    cors_origins: str = "http://localhost:3000,http://localhost:5173"

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    # ── PostgreSQL ────────────────────────────────
    database_url: str = "postgresql+asyncpg://genome:genome_secret@localhost:5432/agent_genome"
    database_url_sync: str = "postgresql://genome:genome_secret@localhost:5432/agent_genome"

    # ── Neo4j ─────────────────────────────────────
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "genome_graph_secret"

    # ── Qdrant ────────────────────────────────────
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection: str = "agent_embeddings"

    # ── JWT Auth ──────────────────────────────────
    jwt_secret_key: str = "dev-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7

    # ── Embeddings ────────────────────────────────
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_dimension: int = 384

    # ── Notifications (optional) ──────────────────
    slack_webhook_url: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    pagerduty_api_key: str = ""


@lru_cache()
def get_settings() -> Settings:
    """Cached singleton — avoids re-reading .env on every request."""
    return Settings()
