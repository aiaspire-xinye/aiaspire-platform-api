"""User schemas"""

from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

from app.models.user import Role


class UserBase(BaseModel):
    """Base user schema"""
    email: EmailStr
    name: Optional[str] = None
    role: Role = Role.EMPLOYEE


class UserCreate(UserBase):
    """User creation schema"""
    password: str
    company_id: str


class UserUpdate(BaseModel):
    """User update schema"""
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[Role] = None


class UserResponse(UserBase):
    """User response schema"""
    id: str
    company_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserWithCompany(UserResponse):
    """User with company information"""
    company_name: str
    company_plan: str