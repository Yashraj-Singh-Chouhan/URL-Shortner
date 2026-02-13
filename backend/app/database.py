from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
import logging

logger = logging.getLogger(__name__)

# Database configuration from environment variables
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:////app/data/shortener.db")

# Ensure data directory exists for SQLite
data_dir = os.path.dirname(DATABASE_URL.replace("sqlite:///", ""))
if data_dir and not data_dir.startswith("///"):
    os.makedirs(data_dir, exist_ok=True)
    logger.info(f"Database directory ensured: {data_dir}")

logger.info(f"Initializing database with URL: {DATABASE_URL}")

# SQLite specific connection arguments
connect_args = {}
if "sqlite" in DATABASE_URL:
    connect_args = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    echo=False,  # Set to True for SQL debugging
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

logger.info("Database engine created successfully")

def get_db():
    """Database session dependency for FastAPI."""
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()
