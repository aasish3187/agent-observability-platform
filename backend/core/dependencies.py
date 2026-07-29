"""
FastAPI dependencies — injectable via ``Depends(...)``.
"""

from __future__ import annotations

from typing import Optional
from uuid import UUID

import hashlib
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.security import decode_token
from backend.database import get_db
from backend.models.user import User, UserRole
from backend.models.api_key import APIKey

security_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Extract JWT from Authorization header, validate, and return the User."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token",
        )
    token = credentials.credentials
    try:
        payload = decode_token(token)
        user_id: str = payload.get("sub")
        token_type: str = payload.get("type")
        if user_id is None or token_type != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )

    result = await db.execute(select(User).where(User.id == UUID(user_id)))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    return user


class SyntheticUser:
    """A minimal user-like object for API key contexts."""
    def __init__(self, workspace_id: UUID, scopes: list):
        self.workspace_id = workspace_id
        self.scopes = scopes
        self.id = None
        self.role = None


async def get_current_user_or_api_key(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    x_genome_api_key: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db),
):
    """
    Accept either a JWT Bearer token (human) OR an API key (SDK).
    Returns a real User or a SyntheticUser for the workspace.
    """
    if credentials:
        return await get_current_user(credentials, db)
    
    if x_genome_api_key:
        key_hash = hashlib.sha256(x_genome_api_key.encode()).hexdigest()
        result = await db.execute(
            select(APIKey).where(APIKey.key_hash == key_hash, APIKey.is_active == True)
        )
        api_key = result.scalar_one_or_none()
        if not api_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or revoked API key",
            )
        return SyntheticUser(workspace_id=api_key.workspace_id, scopes=api_key.scopes)
        
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Must provide either Bearer token or X-Genome-API-Key",
    )


def require_role(*allowed_roles: UserRole):
    """Return a dependency that asserts the current user has one of the allowed roles."""

    async def _check_role(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user.role.value}' does not have permission for this action",
            )
        return user

    return _check_role
