"""Analytics model for SQLAlchemy"""

from sqlalchemy import Column, String, DateTime, JSON, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.database import Base


class Analytics(Base):
    """Analytics model for tracking user events"""
    __tablename__ = "analytics"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(String, nullable=False)
    event = Column(String, nullable=False)
    metadata = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="analytics")

    # Indexes
    __table_args__ = (
        Index("ix_analytics_created_at", "created_at"),
        Index("ix_analytics_product_created", "product_id", "created_at"),
        Index("ix_analytics_user_created", "user_id", "created_at"),
    )

    def __repr__(self):
        return f"<Analytics(id={self.id}, user={self.user_id}, event={self.event})>"