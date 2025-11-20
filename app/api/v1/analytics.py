"""Analytics API endpoints"""

from typing import List, Dict, Any
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import User, Analytics
from app.core.security import get_current_active_user
from app.core.permissions import require_leadership

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("")
async def get_analytics(
    days: int = Query(default=30, ge=1, le=90),
    current_user: User = Depends(require_leadership),
    db: Session = Depends(get_db)
):
    """Get analytics data for the company (Leadership only)"""

    start_date = datetime.utcnow() - timedelta(days=days)

    # Get daily usage
    daily_usage = db.query(
        func.date(Analytics.created_at).label("date"),
        func.count(Analytics.id).label("count")
    ).join(User).filter(
        User.company_id == current_user.company_id,
        Analytics.created_at >= start_date
    ).group_by(func.date(Analytics.created_at)).all()

    # Get product usage breakdown
    product_usage = db.query(
        Analytics.product_id,
        func.count(Analytics.id).label("count")
    ).join(User).filter(
        User.company_id == current_user.company_id,
        Analytics.created_at >= start_date,
        Analytics.event == "PRODUCT_LAUNCH"
    ).group_by(Analytics.product_id).all()

    # Get top users
    top_users = db.query(
        User.email,
        func.count(Analytics.id).label("count")
    ).join(Analytics).filter(
        User.company_id == current_user.company_id,
        Analytics.created_at >= start_date
    ).group_by(User.email).order_by(func.count(Analytics.id).desc()).limit(10).all()

    return {
        "period_days": days,
        "daily_usage": [
            {"date": str(day.date), "count": day.count}
            for day in daily_usage
        ],
        "product_usage": [
            {"product_id": prod.product_id, "count": prod.count}
            for prod in product_usage
        ],
        "top_users": [
            {"email": user.email, "count": user.count}
            for user in top_users
        ]
    }


@router.get("/events")
async def get_recent_events(
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(require_leadership),
    db: Session = Depends(get_db)
):
    """Get recent analytics events (Leadership only)"""

    events = db.query(Analytics).join(User).filter(
        User.company_id == current_user.company_id
    ).order_by(Analytics.created_at.desc()).limit(limit).all()

    return [
        {
            "id": event.id,
            "user_email": event.user.email if event.user else "Unknown",
            "product_id": event.product_id,
            "event": event.event,
            "metadata": event.metadata,
            "created_at": event.created_at.isoformat()
        }
        for event in events
    ]