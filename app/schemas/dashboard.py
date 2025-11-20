"""Dashboard schemas"""

from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime


class DashboardStats(BaseModel):
    """Dashboard statistics"""
    total_users: int
    active_products: int
    total_launches: int
    recent_activity: List[Dict[str, Any]]


class CompanyStats(BaseModel):
    """Company statistics"""
    company_name: str
    plan_type: str
    total_employees: int
    purchased_products: List[str]
    usage_this_month: int