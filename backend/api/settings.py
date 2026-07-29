"""
Settings API — workspace configurations.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.user import User

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("/workspace")
async def get_workspace_settings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Get workspace settings."""
    # MVP mock implementation
    return {
        "workspace_id": current_user.workspace_id,
        "name": current_user.workspace.name if getattr(current_user, "workspace", None) else "Workspace",
        "data_retention_days": 90,
        "alert_channels": ["email", "slack"],
    }
