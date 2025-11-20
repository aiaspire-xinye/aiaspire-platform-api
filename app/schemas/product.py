"""Product schemas"""

from pydantic import BaseModel
from typing import Optional


class ProductBase(BaseModel):
    """Base product schema"""
    name: str
    description: Optional[str] = None
    owner: str
    integration_type: str
    url: Optional[str] = None
    icon_url: Optional[str] = None


class ProductCreate(ProductBase):
    """Product creation schema"""
    pass


class ProductUpdate(BaseModel):
    """Product update schema"""
    name: Optional[str] = None
    description: Optional[str] = None
    url: Optional[str] = None
    icon_url: Optional[str] = None
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    """Product response schema"""
    id: str
    is_active: bool
    is_available: bool = False  # Calculated based on company access

    class Config:
        from_attributes = True


class ProductLaunchRequest(BaseModel):
    """Product launch request"""
    product_id: str


class ProductLaunchResponse(BaseModel):
    """Product launch response"""
    product_id: str
    sso_token: str
    redirect_url: str