"""Audit log API endpoints"""

from typing import Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, AuditLog
from app.core.security import get_current_active_user
from app.core.permissions import require_leadership

router = APIRouter(prefix="/audit-logs", tags=["Audit"])


@router.get("")
async def get_audit_logs(
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    action: Optional[str] = None,
    user_email: Optional[str] = None,
    days: int = Query(default=7, ge=1, le=90),
    current_user: User = Depends(require_leadership),
    db: Session = Depends(get_db)
):
    """Get audit logs for the company (Leadership only)"""

    # Build query
    query = db.query(AuditLog).join(User).filter(
        User.company_id == current_user.company_id
    )

    # Apply filters
    if days:
        start_date = datetime.utcnow() - timedelta(days=days)
        query = query.filter(AuditLog.created_at >= start_date)

    if action:
        query = query.filter(AuditLog.action == action)

    if user_email:
        query = query.filter(User.email == user_email)

    # Get total count
    total = query.count()

    # Get paginated results
    logs = query.order_by(AuditLog.created_at.desc()).offset(offset).limit(limit).all()

    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "logs": [
            {
                "id": log.id,
                "user_email": log.user.email if log.user else "Unknown",
                "action": log.action,
                "resource": log.resource,
                "metadata": log.metadata,
                "ip_address": log.ip_address,
                "user_agent": log.user_agent,
                "created_at": log.created_at.isoformat()
            }
            for log in logs
        ]
    }


@router.get("/actions")
async def get_audit_actions(
    current_user: User = Depends(require_leadership),
    db: Session = Depends(get_db)
):
    """Get distinct audit log actions (Leadership only)"""

    actions = db.query(AuditLog.action).distinct().all()

    return {
        "actions": [action[0] for action in actions]
    }