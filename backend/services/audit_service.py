"""
Audit Service — creates immutable audit records and handles CSV/PDF export.
"""

from __future__ import annotations

import csv
import io
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.audit import AuditActionType, AuditRecord, AuditStatus


async def log_action(
    db: AsyncSession,
    *,
    workspace_id,
    agent_id=None,
    event_id=None,
    action_type: AuditActionType,
    resource: Optional[str] = None,
    status: AuditStatus = AuditStatus.allowed,
    redacted_input: Optional[str] = None,
    redacted_output: Optional[str] = None,
    user_id=None,
) -> AuditRecord:
    """Create an immutable audit record."""
    import json
    import hashlib

    # Fetch last record to get previous_hash
    q = select(AuditRecord).where(AuditRecord.workspace_id == workspace_id).order_by(AuditRecord.created_at.desc()).limit(1)
    last_record = (await db.execute(q)).scalar_one_or_none()
    prev_hash = last_record.integrity_hash if last_record else "GENESIS"

    # Compute new hash
    record_data = {
        "event_id": str(event_id) if event_id else None,
        "agent_id": str(agent_id) if agent_id else None,
        "workspace_id": str(workspace_id),
        "action_type": action_type.value if hasattr(action_type, "value") else action_type,
        "resource": resource,
        "status": status.value if hasattr(status, "value") else status,
    }
    raw_data = f"{prev_hash}|{json.dumps(record_data, sort_keys=True)}"
    new_hash = hashlib.sha256(raw_data.encode()).hexdigest()

    record = AuditRecord(
        id=uuid.uuid4(),
        event_id=event_id,
        agent_id=agent_id,
        workspace_id=workspace_id,
        action_type=action_type,
        resource=resource,
        status=status,
        redacted_input=redacted_input,
        redacted_output=redacted_output,
        user_id=user_id,
        timestamp=datetime.now(timezone.utc),
        previous_hash=prev_hash,
        integrity_hash=new_hash,
    )
    db.add(record)
    return record


async def query_audit_log(
    db: AsyncSession,
    workspace_id,
    *,
    agent_id=None,
    action_type: Optional[str] = None,
    status: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    page: int = 1,
    page_size: int = 50,
) -> tuple:
    """Query audit log with filters. Returns (records, total_count)."""
    conditions = [AuditRecord.workspace_id == workspace_id]

    if agent_id:
        conditions.append(AuditRecord.agent_id == agent_id)
    if action_type:
        conditions.append(AuditRecord.action_type == action_type)
    if status:
        conditions.append(AuditRecord.status == status)
    if start_date:
        conditions.append(AuditRecord.timestamp >= start_date)
    if end_date:
        conditions.append(AuditRecord.timestamp <= end_date)

    # Count
    count_q = select(func.count(AuditRecord.id)).where(and_(*conditions))
    count_result = await db.execute(count_q)
    total = count_result.scalar() or 0

    # Fetch
    query = (
        select(AuditRecord)
        .where(and_(*conditions))
        .order_by(AuditRecord.timestamp.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(query)
    records = result.scalars().all()

    return records, total


def export_audit_csv(records: List[AuditRecord]) -> str:
    """Export audit records to CSV string."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Timestamp", "Agent ID", "Action Type", "Resource",
        "Status", "User ID", "Redacted Input", "Redacted Output",
    ])
    for r in records:
        writer.writerow([
            r.timestamp.isoformat() if r.timestamp else "",
            str(r.agent_id) if r.agent_id else "",
            r.action_type.value if r.action_type else "",
            r.resource or "",
            r.status.value if r.status else "",
            str(r.user_id) if r.user_id else "",
            (r.redacted_input or "")[:200],
            (r.redacted_output or "")[:200],
        ])
    return output.getvalue()


def export_audit_pdf_bytes(records: List[AuditRecord]) -> bytes:
    """Generate a PDF report from audit records using reportlab."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
    except ImportError:
        # Fallback: return CSV as bytes if reportlab not available
        csv_str = export_audit_csv(records)
        return csv_str.encode("utf-8")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    elements = []

    # Title
    elements.append(Paragraph("Agent Genome — Audit Trail Report", styles["Title"]))
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph(
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} "
        f"| Records: {len(records)}",
        styles["Normal"],
    ))
    elements.append(Spacer(1, 0.3 * inch))

    # Table data
    data = [["Timestamp", "Agent", "Action", "Resource", "Status", "User"]]
    for r in records[:200]:  # Limit to 200 rows for PDF
        data.append([
            r.timestamp.strftime("%Y-%m-%d %H:%M") if r.timestamp else "",
            str(r.agent_id)[:8] if r.agent_id else "",
            r.action_type.value if r.action_type else "",
            (r.resource or "")[:30],
            r.status.value if r.status else "",
            str(r.user_id)[:8] if r.user_id else "",
        ])

    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
    ]))
    elements.append(table)

    doc.build(elements)
    return buffer.getvalue()


async def verify_chain(db: AsyncSession, workspace_id: uuid.UUID) -> dict:
    """Walk the audit chain to detect tampering."""
    import json
    import hashlib
    
    q = select(AuditRecord).where(AuditRecord.workspace_id == workspace_id).order_by(AuditRecord.created_at.asc())
    records = (await db.execute(q)).scalars().all()
    
    if not records:
        return {"status": "valid", "message": "No records to verify", "count": 0}
        
    expected_prev_hash = "GENESIS"
    for idx, record in enumerate(records):
        if record.previous_hash != expected_prev_hash:
            return {
                "status": "invalid",
                "message": f"Chain broken at record {record.id}: expected prev_hash {expected_prev_hash} but got {record.previous_hash}",
                "broken_at_index": idx
            }
            
        record_data = {
            "event_id": str(record.event_id) if record.event_id else None,
            "agent_id": str(record.agent_id) if record.agent_id else None,
            "workspace_id": str(workspace_id),
            "action_type": record.action_type.value if hasattr(record.action_type, "value") else record.action_type,
            "resource": record.resource,
            "status": record.status.value if hasattr(record.status, "value") else record.status,
        }
        raw_data = f"{expected_prev_hash}|{json.dumps(record_data, sort_keys=True)}"
        expected_integrity_hash = hashlib.sha256(raw_data.encode()).hexdigest()
        
        if record.integrity_hash != expected_integrity_hash:
            return {
                "status": "invalid",
                "message": f"Data tampering detected at record {record.id}: integrity hash mismatch",
                "broken_at_index": idx
            }
            
        expected_prev_hash = expected_integrity_hash
        
    return {"status": "valid", "message": "Audit chain integrity verified", "count": len(records)}
