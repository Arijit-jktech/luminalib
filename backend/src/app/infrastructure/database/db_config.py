from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from .models import Base
import os
import sys

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError(
        "Environment variable DATABASE_URL is not set.\n"
        "Set it to a valid SQLAlchemy URL before starting the backend.\n"
        "Example: export DATABASE_URL='postgresql://postgres:password@db:5432/lumina_db'\n"
        "If you run with Docker Compose, run `docker compose up --build` (compose injects this for the `api` service from DB_* vars)."
    )

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initializes the database, extensions, and tables."""
    with engine.connect() as conn:
        # Enable pgvector extension
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
    
    # Create all tables defined in models.py
    Base.metadata.create_all(bind=engine)