#!/usr/bin/env python3
"""
Data migration script from Prisma (existing Next.js app) to SQLAlchemy (new FastAPI app)
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

import psycopg2
from psycopg2.extras import RealDictCursor
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import User, Company, Product, Analytics, AuditLog
from app.config import settings

# Source database (Prisma/Next.js)
SOURCE_DB_URL = os.getenv("SOURCE_DATABASE_URL", "postgresql://user:pass@localhost/source_db")

# Target database (SQLAlchemy/FastAPI)
TARGET_DB_URL = settings.DATABASE_URL


def migrate_companies(source_conn, target_session):
    """Migrate companies from source to target database"""
    print("Migrating companies...")

    with source_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute('SELECT * FROM "Company"')
        companies = cursor.fetchall()

        for company_data in companies:
            company = Company(
                id=company_data['id'],
                name=company_data['name'],
                purchased_products=company_data.get('purchasedProducts', []),
                plan_type=company_data.get('planType', 'basic'),
                created_at=company_data['createdAt'],
                updated_at=company_data['updatedAt']
            )
            target_session.merge(company)

        target_session.commit()
        print(f"Migrated {len(companies)} companies")


def migrate_users(source_conn, target_session):
    """Migrate users from source to target database"""
    print("Migrating users...")

    with source_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute('SELECT * FROM "User"')
        users = cursor.fetchall()

        for user_data in users:
            user = User(
                id=user_data['id'],
                email=user_data['email'],
                password=user_data['password'],
                name=user_data.get('name'),
                role=user_data.get('role', 'EMPLOYEE'),
                company_id=user_data['companyId'],
                created_at=user_data['createdAt'],
                updated_at=user_data['updatedAt']
            )
            target_session.merge(user)

        target_session.commit()
        print(f"Migrated {len(users)} users")


def migrate_products(source_conn, target_session):
    """Migrate products from source to target database"""
    print("Migrating products...")

    with source_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute('SELECT * FROM "Product"')
        products = cursor.fetchall()

        for product_data in products:
            product = Product(
                id=product_data['id'],
                name=product_data['name'],
                description=product_data.get('description'),
                owner=product_data['owner'],
                integration_type=product_data['integrationType'],
                url=product_data.get('url'),
                icon_url=product_data.get('iconUrl'),
                is_active=product_data.get('isActive', True)
            )
            target_session.merge(product)

        target_session.commit()
        print(f"Migrated {len(products)} products")


def migrate_analytics(source_conn, target_session):
    """Migrate analytics from source to target database"""
    print("Migrating analytics...")

    with source_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute('SELECT * FROM "Analytics"')
        analytics_data = cursor.fetchall()

        for analytics_item in analytics_data:
            analytics = Analytics(
                id=analytics_item['id'],
                user_id=analytics_item['userId'],
                product_id=analytics_item['productId'],
                event=analytics_item['event'],
                metadata=analytics_item.get('metadata'),
                created_at=analytics_item['createdAt']
            )
            target_session.merge(analytics)

        # Commit in batches for better performance
        if len(analytics_data) > 1000:
            for i in range(0, len(analytics_data), 1000):
                target_session.commit()
        else:
            target_session.commit()

        print(f"Migrated {len(analytics_data)} analytics records")


def migrate_audit_logs(source_conn, target_session):
    """Migrate audit logs from source to target database"""
    print("Migrating audit logs...")

    with source_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute('SELECT * FROM "AuditLog"')
        audit_logs = cursor.fetchall()

        for log_data in audit_logs:
            audit_log = AuditLog(
                id=log_data['id'],
                user_id=log_data['userId'],
                action=log_data['action'],
                resource=log_data.get('resource'),
                metadata=log_data.get('metadata'),
                ip_address=log_data.get('ipAddress'),
                user_agent=log_data.get('userAgent'),
                created_at=log_data['createdAt']
            )
            target_session.merge(audit_log)

        # Commit in batches for better performance
        if len(audit_logs) > 1000:
            for i in range(0, len(audit_logs), 1000):
                target_session.commit()
        else:
            target_session.commit()

        print(f"Migrated {len(audit_logs)} audit log records")


def main():
    """Main migration function"""
    print("Starting data migration...")
    print(f"Source DB: {SOURCE_DB_URL}")
    print(f"Target DB: {TARGET_DB_URL}")

    try:
        # Connect to source database
        source_conn = psycopg2.connect(SOURCE_DB_URL)

        # Create target database engine and session
        target_engine = create_engine(TARGET_DB_URL)

        # Create all tables in target database
        Base.metadata.create_all(bind=target_engine)

        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=target_engine)
        target_session = SessionLocal()

        # Run migrations in order (respecting foreign key constraints)
        migrate_companies(source_conn, target_session)
        migrate_users(source_conn, target_session)
        migrate_products(source_conn, target_session)
        migrate_analytics(source_conn, target_session)
        migrate_audit_logs(source_conn, target_session)

        print("Migration completed successfully!")

    except Exception as e:
        print(f"Migration failed: {e}")
        sys.exit(1)

    finally:
        source_conn.close()
        target_session.close()


if __name__ == "__main__":
    main()