"""Database session management."""
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Create async engine (lazy initialization)
engine = None
AsyncSessionLocal = None


def initialize_db():
    """Initialize database engine and session factory."""
    global engine, AsyncSessionLocal
    
    if not settings.use_database:
        logger.info("Database disabled, using in-memory storage")
        return
    
    try:
        engine = create_async_engine(
            settings.database_url,
            echo=settings.debug,
            future=True,
        )
        
        AsyncSessionLocal = async_sessionmaker(
            engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )
        logger.info("Database engine initialized")
    except Exception as e:
        logger.warning(f"Failed to initialize database: {e}")


# Initialize on import if database is enabled
if settings.use_database:
    initialize_db()


async def get_db() -> AsyncSession:
    """
    Dependency for getting database session.
    
    Yields:
        AsyncSession: Database session
        
    Raises:
        RuntimeError: If database is not available
    """
    if not settings.use_database or engine is None:
        raise RuntimeError("Database is not available")
    
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
