"""
Audit API — query and export the immutable audit trail.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Optional

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.dependencies import get_current_user, require_role
from backend.database import get_db
from backend.models.user import User, UserRole
from backend.schemas.audit import AuditListOut, AuditRecordOut
from backend.services.audit_service import (
    export_audit_csv,
    export_audit_pdf_bytes,
    query_audit_log,
)

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("", response_model=AuditListOut)
async def list_audit_logs(
    agent_id: Optional[uuid.UUID] = None,
    action_type: Optional[str] = None,
    status: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Query the immutable audit log."""
    records, total = await query_audit_log(
        db,
        workspace_id=current_user.workspace_id,
        agent_id=agent_id,
        action_type=action_type,
        status=status,
        start_date=start_date,
        end_date=end_date,
        page=(skip // limit) + 1,
        page_size=limit,
    )

    out = []
    for r in records:
        obj = AuditRecordOut.model_validate(r)
        obj.agent_name = r.agent.name if getattr(r, "agent", None) else None
        obj.user_name = r.user.full_name if getattr(r, "user", None) else None
        out.append(obj)

    return {
        "records": out,
        "total": total,
        "page": (skip // limit) + 1,
        "page_size": limit,
    }


@router.get("/export/csv")
async def export_audit_log_csv(
    agent_id: Optional[uuid.UUID] = None,
    action_type: Optional[str] = None,
    status: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db),
    # Only admins and finance can export audit logs
    current_user: User = Depends(require_role(UserRole.admin, UserRole.finance)),
) -> Response:
    """Export audit logs to CSV format."""
    records, _ = await query_audit_log(
        db,
        workspace_id=current_user.workspace_id,
        agent_id=agent_id,
        action_type=action_type,
        status=status,
        start_date=start_date,
        end_date=end_date,
        page=1,
        page_size=10000,  # Limit export to 10k records
    )

    csv_data = export_audit_csv(records)
    
    filename = f"audit_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/export/pdf")
async def export_audit_log_pdf(
    agent_id: Optional[uuid.UUID] = None,
    action_type: Optional[str] = None,
    status: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin, UserRole.finance)),
) -> Response:
    """Export audit logs to a formatted PDF report."""
    records, _ = await query_audit_log(
        db,
        workspace_id=current_user.workspace_id,
        agent_id=agent_id,
        action_type=action_type,
        status=status,
        start_date=start_date,
        end_date=end_date,
        page=1,
        page_size=200,  # Limit PDF to 200 records to avoid huge files
    )

    pdf_bytes = export_audit_pdf_bytes(records)
    
    filename = f"audit_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    
    # Check if reportlab failed and returned CSV bytes instead
    if pdf_bytes.startswith(b"Timestamp,Agent ID"):
        return Response(
            content=pdf_bytes,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={filename.replace('.pdf', '.csv')}"},
        )
        
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/verify")
async def verify_audit_log_chain(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin)),
) -> Any:
    """Verify the integrity of the audit log chain for the workspace."""
    from backend.services.audit_service import verify_chain
    return await verify_chain(db, current_user.workspace_id)
