"""
Database configuration and session management
Stable for:
- Windows
- uvicorn --reload
- Python 3.11–3.13
- SQLAlchemy 2.x
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Load environment variables
load_dotenv()

# Explicit driver choice (IMPORTANT)
# Use psycopg2 for maximum Windows stability
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://neurowall:password@localhost:5432/neurowall"
)

# SQLAlchemy base
Base = declarative_base()

# Engine (sync, stable)
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

def get_db():
    """
    FastAPI dependency that provides a database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


