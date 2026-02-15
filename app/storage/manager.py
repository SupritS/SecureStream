"""Storage manager that handles database or in-memory fallback."""
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.storage.memory import memory_storage
import logging

logger = logging.getLogger(__name__)

# Global flag to track database availability
_db_available: Optional[bool] = None


async def check_database_availability() -> bool:
    """
    Check if database is available.
    
    Returns:
        True if database is available, False otherwise
    """
    global _db_available
    
    if not settings.use_database:
        _db_available = False
        return False
    
    if _db_available is not None:
        return _db_available
    
    try:
        from app.db.session import engine
        if engine is None:
            _db_available = False
            return False
        from sqlalchemy import text
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        _db_available = True
        logger.info("Database connection successful")
        return True
    except Exception as e:
        _db_available = False
        logger.warning(f"Database not available, using in-memory storage: {e}")
        return False


def get_storage_mode() -> str:
    """
    Get current storage mode.
    
    Returns:
        'database' or 'memory'
    """
    if not settings.use_database:
        return "memory"
    if _db_available is False:
        return "memory"
    return "database"


async def get_db_or_memory():
    """
    Get database session if available, otherwise return None for in-memory.
    
    Returns:
        AsyncSession if database is available, None otherwise
    """
    if not await check_database_availability():
        return None
    
    try:
        from app.db.session import get_db
        async for session in get_db():
            return session
    except Exception:
        return None
