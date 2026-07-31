"""
Database Connection Utility Module.
Handles SQLAlchemy engine creation and configuration loading from environment variables.
"""

import os
import logging
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, URL

# Set up logging
logger = logging.getLogger(__name__)

# Load environment variables from .env
load_dotenv()


def get_db_credentials() -> dict:
    """Retrieve database connection parameters from environment variables."""
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    database = os.getenv("DB_NAME", "pharma_analytics")
    user = os.getenv("DB_USER", "postgres")
    password = os.getenv("DB_PASSWORD")

    if not password:
        logger.warning("DB_PASSWORD environment variable is not set. Connection may fail if password is required.")

    return {
        "host": host,
        "port": port,
        "database": database,
        "user": user,
        "password": password
    }


def get_engine() -> Engine:
    """Create and return a SQLAlchemy database engine using credentials from environment variables."""
    creds = get_db_credentials()
    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=creds["user"],
        password=creds["password"],
        host=creds["host"],
        port=int(creds["port"]),
        database=creds["database"]
    )
    return create_engine(connection_url, echo=False, pool_pre_ping=True)


def test_connection() -> bool:
    """Test database connectivity."""
    try:
        engine = get_engine()
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1;"))
            logger.info("Database connection test successful.")
            return True
    except Exception as e:
        logger.error(f"Database connection error: {e}")
        return False
