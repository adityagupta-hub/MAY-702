#!/usr/bin/env python3
"""
Migrate database schema
Using SQLAlchemy, no Alembic
"""

from app.core.database import Base, engine
from app.models import *

def migrate():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Migration complete!")

if __name__ == "__main__":
    migrate()
