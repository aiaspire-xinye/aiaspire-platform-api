"""Dashboard API endpoints"""

from typing import List
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import User, Company, Product, Analytics, Role
from app.schemas.dashboard import DashboardStats, CompanyStats
from app.core.security import get_current_active_user
from app.core.permissions import require_leadership

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    current_user: User = Depends(require_leadership),
    db: Session = Depends(get_db)
):
    """Get dashboard statistics (Leadership only)"""

    # Get company users count
    total_users = db.query(User).filter(
        User.company_id == current_user.company_id
    ).count()

    # Get active products count
    company = db.query(Company).filter(
        Company.id == current_user.company_id
    ).first()
    active_products = len(company.purchased_products) if company else 0

    # Get total launches in last 30 days
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    total_launches = db.query(Analytics).join(User).filter(
        User.company_id == current_user.company_id,
        Analytics.event == "PRODUCT_LAUNCH",
        Analytics.created_at >= thirty_days_ago
    ).count()

    # Get recent activity
    recent_activities = db.query(Analytics).join(User).filter(
        User.company_id == current_user.company_id,
        Analytics.created_at >= thirty_days_ago
    ).order_by(Analytics.created_at.desc()).limit(10).all()

    recent_activity = [
        {
            "event": activity.event,
            "product_id": activity.product_id,
            "user_email": activity.user.email if activity.user else "Unknown",
            "timestamp": activity.created_at.isoformat()
        }
        for activity in recent_activities
    ]

    return DashboardStats(
        total_users=total_users,
        active_products=active_products,
        total_launches=total_launches,
        recent_activity=recent_activity
    )


@router.get("/company", response_model=CompanyStats)
async def get_company_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get company statistics"""

    # Get company details
    company = db.query(Company).filter(
        Company.id == current_user.company_id
    ).first()

    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found"
        )

    # Get employee count
    total_employees = db.query(User).filter(
        User.company_id == company.id
    ).count()

    # Get usage this month
    first_day_of_month = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    usage_this_month = db.query(Analytics).join(User).filter(
        User.company_id == company.id,
        Analytics.event == "PRODUCT_LAUNCH",
        Analytics.created_at >= first_day_of_month
    ).count()

    return CompanyStats(
        company_name=company.name,
        plan_type=company.plan_type,
        total_employees=total_employees,
        purchased_products=company.purchased_products or [],
        usage_this_month=usage_this_month
    )