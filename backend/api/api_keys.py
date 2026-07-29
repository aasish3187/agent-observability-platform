"""
API Key management routes.
"""

import hashlib
import secrets
from typing import Any, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.dependencies import get_current_user, require_role
from backend.database import get_db
from backend.models.api_key import APIKey
from backend.models.user import User, UserRole

router = APIRouter(prefix="/api-keys", tags=["api-keys"])


class APIKeyCreate(BaseModel):
    name: str
    scopes: List[str] = ["events:write"]


class APIKeyOut(BaseModel):
    id: UUID
    name: str
    prefix: str
    scopes: List[str]
    is_active: bool
    created_at: Any
    
    class Config:
        from_attributes = True


class APIKeyCreateOut(APIKeyOut):
    plaintext_key: str


@router.post(
    "",
    response_model=APIKeyCreateOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.admin))],
)
async def create_api_key(
    data: APIKeyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Create a new API key for the workspace. Returns the plaintext key exactly once."""
    raw_key = f"sk-genome-{secrets.token_urlsafe(32)}"
    key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
    prefix = raw_key[:10]
    
    new_key = APIKey(
        key_hash=key_hash,
        prefix=prefix,
        name=data.name,
        workspace_id=current_user.workspace_id,
        created_by=current_user.id,
        scopes=data.scopes,
    )
    
    db.add(new_key)
    await db.commit()
    await db.refresh(new_key)
    
    return {
        "id": new_key.id,
        "name": new_key.name,
        "prefix": new_key.prefix,
        "scopes": new_key.scopes,
        "is_active": new_key.is_active,
        "created_at": new_key.created_at,
        "plaintext_key": raw_key,
    }


@router.get("", response_model=List[APIKeyOut])
async def list_api_keys(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """List all API keys for the current workspace."""
    result = await db.execute(
        select(APIKey)
        .where(APIKey.workspace_id == current_user.workspace_id)
        .order_by(APIKey.created_at.desc())
    )
    return result.scalars().all()


@router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_api_key(
    key_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Revoke (deactivate) an API key."""
    result = await db.execute(
        select(APIKey).where(
            APIKey.id == key_id, APIKey.workspace_id == current_user.workspace_id
        )
    )
    api_key = result.scalar_one_or_none()
    
    if not api_key:
        raise HTTPException(status_code=404, detail="API Key not found")
        
    api_key.is_active = False
    await db.commit()
