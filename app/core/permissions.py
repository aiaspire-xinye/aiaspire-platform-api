"""Role-based access control and permissions"""

from typing import List
from fastapi import HTTPException, status, Depends

from app.models.user import User, Role
from app.core.security import get_current_active_user


class PermissionChecker:
    """Check if user has required permissions"""

    def __init__(self, allowed_roles: List[Role]):
        self.allowed_roles = allowed_roles

    def __call__(self, user: User = Depends(get_current_active_user)) -> User:
        if user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
        return user


# Pre-configured permission checkers
require_leadership = PermissionChecker([Role.LEADERSHIP])
require_any_role = PermissionChecker([Role.LEADERSHIP, Role.EMPLOYEE])


def check_resource_access(user: User, resource_company_id: str) -> bool:
    """Check if user has access to a company resource"""
    return user.company_id == resource_company_id


def check_product_access(user: User, product_id: str) -> bool:
    """Check if user's company has access to a product"""
    if not user.company:
        return False
    return user.company.has_product_access(product_id)