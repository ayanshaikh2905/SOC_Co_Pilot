"""
db/database.py
--------------
SQLAlchemy Async Database connection and session management.
Supports PostgreSQL (via asyncpg) and SQLite (via aiosqlite).
"""

import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base

from config.settings import settings

logger = logging.getLogger(__name__)

# Base class for SQLAlchemy ORM models
Base = declarative_base()


def get_db_url() -> str:
    """
    Returns sanitized database URL for async SQLAlchemy.
    Converts standard 'postgresql://' to 'postgresql+asyncpg://' if needed.
    Falls back to a local SQLite database if DATABASE_URL is not set.
    """
    raw_url = settings.DATABASE_URL.strip()
    if not raw_url:
        logger.info("DATABASE_URL not set. Defaulting to local SQLite database (soc_copilot.db).")
        return "sqlite+aiosqlite:///./soc_copilot.db"

    if raw_url.startswith("postgresql://"):
        return raw_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    if raw_url.startswith("postgres://"):
        return raw_url.replace("postgres://", "postgresql+asyncpg://", 1)

    return raw_url


DATABASE_URL = get_db_url()
is_sqlite = DATABASE_URL.startswith("sqlite")

# Engine options
engine_kwargs = {"echo": False}
if not is_sqlite:
    engine_kwargs.update({
        "pool_size": 10,
        "max_overflow": 20,
        "pool_pre_ping": True,
    })

engine = create_async_engine(DATABASE_URL, **engine_kwargs)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def init_db():
    """
    Initialize database schema (create tables if they don't exist).
    """
    try:
        async with engine.begin() as conn:
            # Import models to ensure they are registered with Base.metadata
            import db.models  # noqa: F401
            await conn.run_sync(Base.metadata.create_all)
        logger.info(f"Database initialized successfully using URL: {DATABASE_URL.split('@')[-1] if '@' in DATABASE_URL else DATABASE_URL}")
    except Exception as e:
        logger.error(f"Failed to initialize database schema: {e}")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that yields an AsyncSession for database transactions.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()
