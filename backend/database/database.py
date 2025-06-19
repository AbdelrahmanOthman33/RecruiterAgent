from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
from contextlib import contextmanager
import os

# Get database URL from environment variable or use default SQLite
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///agents.db")

# Create engine
engine = create_engine(DATABASE_URL)

# Create session factory
# Prevent SQLAlchemy from expiring ORM objects on commit so that attributes
# remain accessible after the session closes. This helps avoid DetachedInstanceError
# when objects are used outside the session scope (e.g., in WebSocket handlers).
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
)

@contextmanager
def get_db():
    """Provide a transactional scope around a series of operations."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_db_session():
    """Dependency-friendly generator that yields a database session."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def init_db():
    """Initialize the database, creating all tables."""
    from .models import Base
    Base.metadata.create_all(bind=engine) 