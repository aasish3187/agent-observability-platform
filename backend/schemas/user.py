"""
Pydantic schemas for User, Workspace, Team — request / response shapes.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from backend.models.user import UserRole


# ── Workspace ────────────────────────────────────


class WorkspaceCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    email_domain: Optional[str] = None
    data_residency: str = "US"
    timezone: str = "UTC"


class WorkspaceOut(BaseModel):
    id: UUID
    name: str
    url_slug: str
    email_domain: Optional[str]
    data_residency: str
    timezone: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Team ─────────────────────────────────────────


class TeamCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


class TeamOut(BaseModel):
    id: UUID
    name: str
    workspace_id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}


# ── User ─────────────────────────────────────────


class UserRegister(BaseModel):
    email: str = Field(..., max_length=320)
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=1, max_length=255)
    workspace_name: str = Field(..., min_length=2, max_length=255)


class UserLogin(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    id: UUID
    email: str
    full_name: str
    role: UserRole
    workspace_id: UUID
    team_id: Optional[UUID] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut


class TokenRefresh(BaseModel):
    refresh_token: str
