"""Product model for SQLAlchemy"""

from sqlalchemy import Column, String, Boolean
import uuid

from app.database import Base


class Product(Base):
    """Product model"""
    __tablename__ = "products"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    owner = Column(String, nullable=False, index=True)
    integration_type = Column(String, nullable=False)
    url = Column(String, nullable=True)
    icon_url = Column(String, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    def __repr__(self):
        return f"<Product(id={self.id}, name={self.name}, owner={self.owner})>"