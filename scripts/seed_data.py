#!/usr/bin/env python3
"""
Seed data script for initial database setup
"""

import sys
from pathlib import Path
from datetime import datetime
import uuid

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import User, Company, Product, Role
from app.core.security import get_password_hash
from app.config import settings


def seed_companies(session):
    """Create initial companies"""
    companies = [
        {
            "id": str(uuid.uuid4()),
            "name": "AI Aspire",
            "purchased_products": ["deeplearning", "chat", "voice"],
            "plan_type": "enterprise",
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Bain & Company",
            "purchased_products": ["deeplearning", "chat"],
            "plan_type": "professional",
        },
    ]

    for company_data in companies:
        company = Company(**company_data)
        session.merge(company)

    session.commit()
    return {c["name"]: c["id"] for c in companies}


def seed_users(session, company_ids):
    """Create initial users"""
    users = [
        {
            "id": str(uuid.uuid4()),
            "email": "andrew@aiaspire.com",
            "password": get_password_hash("demo123"),
            "name": "Andrew Ng",
            "role": Role.LEADERSHIP,
            "company_id": company_ids["AI Aspire"],
        },
        {
            "id": str(uuid.uuid4()),
            "email": "jane@bain.com",
            "password": get_password_hash("demo123"),
            "name": "Jane Smith",
            "role": Role.EMPLOYEE,
            "company_id": company_ids["Bain & Company"],
        },
        {
            "id": str(uuid.uuid4()),
            "email": "john@bain.com",
            "password": get_password_hash("demo123"),
            "name": "John Doe",
            "role": Role.LEADERSHIP,
            "company_id": company_ids["Bain & Company"],
        },
    ]

    for user_data in users:
        user = User(**user_data)
        session.merge(user)

    session.commit()
    print(f"Created {len(users)} users")


def seed_products(session):
    """Create initial products"""
    products = [
        {
            "id": "deeplearning",
            "name": "DeepLearning.AI",
            "description": "AI courses and certifications from Andrew Ng",
            "owner": "DeepLearning.AI",
            "integration_type": "oauth",
            "url": "https://www.deeplearning.ai",
            "is_active": True,
        },
        {
            "id": "chat",
            "name": "AI Chat Assistant",
            "description": "Enterprise AI chat solution for customer support",
            "owner": "AI Aspire",
            "integration_type": "api",
            "url": "https://chat.aiaspire.com",
            "is_active": True,
        },
        {
            "id": "voice",
            "name": "Voice Interview",
            "description": "AI-powered voice interview platform",
            "owner": "AI Aspire",
            "integration_type": "embedded",
            "url": "https://voice.aiaspire.com",
            "is_active": True,
        },
        {
            "id": "analytics",
            "name": "AI Analytics",
            "description": "Advanced analytics and insights platform",
            "owner": "AI Aspire",
            "integration_type": "api",
            "url": "https://analytics.aiaspire.com",
            "is_active": False,
        },
    ]

    for product_data in products:
        product = Product(**product_data)
        session.merge(product)

    session.commit()
    print(f"Created {len(products)} products")


def main():
    """Main seed function"""
    print(f"Seeding database: {settings.DATABASE_URL}")

    # Create engine and session
    engine = create_engine(settings.DATABASE_URL)

    # Create all tables
    Base.metadata.create_all(bind=engine)

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()

    try:
        # Seed data
        company_ids = seed_companies(session)
        seed_users(session, company_ids)
        seed_products(session)

        print("Database seeded successfully!")
        print("\nDemo credentials:")
        print("Leadership: andrew@aiaspire.com / demo123")
        print("Employee: jane@bain.com / demo123")

    except Exception as e:
        print(f"Seeding failed: {e}")
        session.rollback()
        raise

    finally:
        session.close()


if __name__ == "__main__":
    main()