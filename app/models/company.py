"""Company model for SQLAlchemy"""

from sqlalchemy import Column, String, DateTime, JSON, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.database import Base


class Company(Base):
    """Company model"""
    __tablename__ = "companies"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False, index=True)
    purchased_products = Column(ARRAY(String), default=list, nullable=False)
    plan_type = Column(String, default="basic", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    users = relationship("User", back_populates="company", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Company(id={self.id}, name={self.name}, plan={self.plan_type})>"

    def has_product_access(self, product_id: str) -> bool:
        """Check if company has access to a specific product"""
        return product_id in (self.purchased_products or [])