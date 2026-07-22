"""
Async SQLAlchemy engine setup. One engine per process, reused everywhere.
"""
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.config.settings import settings

engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)