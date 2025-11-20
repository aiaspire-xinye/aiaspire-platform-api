"""Product API endpoints"""

from typing import List
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from jose import jwt
import uuid

from app.database import get_db
from app.models import User, Product, Analytics, AuditLog
from app.schemas.product import ProductResponse, ProductLaunchRequest, ProductLaunchResponse
from app.core.security import get_current_active_user
from app.core.permissions import check_product_access
from app.config import settings

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=List[ProductResponse])
async def get_products(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all products with availability status"""

    # Get all active products
    products = db.query(Product).filter(Product.is_active == True).all()

    # Load company relationship
    db.refresh(current_user, ["company"])

    # Check availability for each product
    product_responses = []
    for product in products:
        is_available = check_product_access(current_user, product.id)

        product_responses.append(ProductResponse(
            id=product.id,
            name=product.name,
            description=product.description,
            owner=product.owner,
            integration_type=product.integration_type,
            url=product.url,
            icon_url=product.icon_url,
            is_active=product.is_active,
            is_available=is_available
        ))

    return product_responses


@router.post("/launch", response_model=ProductLaunchResponse)
async def launch_product(
    request: Request,
    launch_request: ProductLaunchRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Launch a product with SSO token"""

    # Check if user has access to the product
    if not check_product_access(current_user, launch_request.product_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your company does not have access to this product"
        )

    # Get product details
    product = db.query(Product).filter(
        Product.id == launch_request.product_id,
        Product.is_active == True
    ).first()

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found or inactive"
        )

    # Create SSO token for the product
    sso_token_data = {
        "sub": current_user.email,
        "name": current_user.name,
        "company_id": current_user.company_id,
        "company_name": current_user.company.name if current_user.company else "",
        "role": current_user.role.value,
        "product_id": product.id,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(minutes=5)  # Short-lived token
    }

    sso_token = jwt.encode(
        sso_token_data,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    # Log the product launch
    analytics_event = Analytics(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        product_id=product.id,
        event="PRODUCT_LAUNCH",
        metadata={
            "integration_type": product.integration_type,
            "timestamp": datetime.utcnow().isoformat()
        }
    )
    db.add(analytics_event)

    # Add audit log
    audit_log = AuditLog(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        action="PRODUCT_LAUNCH",
        resource=f"product/{product.id}",
        metadata={"product_name": product.name},
        ip_address=request.client.host,
        user_agent=request.headers.get("user-agent")
    )
    db.add(audit_log)

    db.commit()

    # Build redirect URL
    redirect_url = f"{product.url}?token={sso_token}" if product.url else ""

    return ProductLaunchResponse(
        product_id=product.id,
        sso_token=sso_token,
        redirect_url=redirect_url
    )