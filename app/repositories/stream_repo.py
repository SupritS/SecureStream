"""Stream repository for database operations."""
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models.stream import Stream, StreamSession


class StreamRepository:
    """Repository for stream CRUD operations."""
    
    @staticmethod
    async def create(
        session: AsyncSession,
        camera_id: UUID,
        stream_key: str
    ) -> Stream:
        """
        Create a new stream.
        
        Args:
            session: Database session
            camera_id: Camera ID
            stream_key: Unique stream key
            
        Returns:
            Created stream
        """
        stream = Stream(
            camera_id=camera_id,
            stream_key=stream_key,
            is_live=False
        )
        session.add(stream)
        await session.commit()
        await session.refresh(stream)
        return stream
    
    @staticmethod
    async def get_by_id(session: AsyncSession, stream_id: UUID) -> Optional[Stream]:
        """
        Get stream by ID.
        
        Args:
            session: Database session
            stream_id: Stream ID
            
        Returns:
            Stream if found, None otherwise
        """
        result = await session.execute(select(Stream).where(Stream.id == stream_id))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_by_stream_key(
        session: AsyncSession,
        stream_key: str
    ) -> Optional[Stream]:
        """
        Get stream by stream key.
        
        Args:
            session: Database session
            stream_key: Stream key
            
        Returns:
            Stream if found, None otherwise
        """
        result = await session.execute(
            select(Stream).where(Stream.stream_key == stream_key)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_by_camera_id(
        session: AsyncSession,
        camera_id: UUID
    ) -> list[Stream]:
        """
        Get all streams for a camera.
        
        Args:
            session: Database session
            camera_id: Camera ID
            
        Returns:
            List of streams
        """
        result = await session.execute(
            select(Stream).where(Stream.camera_id == camera_id)
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def get_all(
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> list[Stream]:
        """
        Get all streams with pagination.
        
        Args:
            session: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of streams
        """
        result = await session.execute(
            select(Stream).offset(skip).limit(limit).order_by(Stream.created_at.desc())
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def update_live_status(
        session: AsyncSession,
        stream_id: UUID,
        is_live: bool
    ) -> Optional[Stream]:
        """
        Update stream live status.
        
        Args:
            session: Database session
            stream_id: Stream ID
            is_live: Live status
            
        Returns:
            Updated stream if found, None otherwise
        """
        stream = await StreamRepository.get_by_id(session, stream_id)
        if not stream:
            return None
        
        stream.is_live = is_live
        await session.commit()
        await session.refresh(stream)
        return stream
    
    @staticmethod
    async def delete(session: AsyncSession, stream_id: UUID) -> bool:
        """
        Delete a stream.
        
        Args:
            session: Database session
            stream_id: Stream ID
            
        Returns:
            True if deleted, False if not found
        """
        stream = await StreamRepository.get_by_id(session, stream_id)
        if not stream:
            return False
        
        await session.delete(stream)
        await session.commit()
        return True


class StreamSessionRepository:
    """Repository for stream session CRUD operations."""
    
    @staticmethod
    async def create(
        session: AsyncSession,
        stream_id: UUID,
        viewer_id: Optional[UUID] = None
    ) -> StreamSession:
        """
        Create a new stream session.
        
        Args:
            session: Database session
            stream_id: Stream ID
            viewer_id: Viewer user ID (optional)
            
        Returns:
            Created stream session
        """
        stream_session = StreamSession(
            stream_id=stream_id,
            viewer_id=viewer_id
        )
        session.add(stream_session)
        await session.commit()
        await session.refresh(stream_session)
        return stream_session
    
    @staticmethod
    async def get_by_id(
        session: AsyncSession,
        session_id: UUID
    ) -> Optional[StreamSession]:
        """
        Get stream session by ID.
        
        Args:
            session: Database session
            session_id: Stream session ID
            
        Returns:
            Stream session if found, None otherwise
        """
        result = await session.execute(
            select(StreamSession).where(StreamSession.id == session_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_active_by_stream(
        session: AsyncSession,
        stream_id: UUID
    ) -> list[StreamSession]:
        """
        Get active sessions for a stream (not ended).
        
        Args:
            session: Database session
            stream_id: Stream ID
            
        Returns:
            List of active stream sessions
        """
        result = await session.execute(
            select(StreamSession).where(
                StreamSession.stream_id == stream_id,
                StreamSession.ended_at.is_(None)
            )
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def end_session(
        session: AsyncSession,
        session_id: UUID
    ) -> Optional[StreamSession]:
        """
        End a stream session.
        
        Args:
            session: Database session
            session_id: Stream session ID
            
        Returns:
            Updated stream session if found, None otherwise
        """
        from datetime import datetime
        
        stream_session = await StreamSessionRepository.get_by_id(session, session_id)
        if not stream_session:
            return None
        
        stream_session.ended_at = datetime.utcnow()
        await session.commit()
        await session.refresh(stream_session)
        return stream_session
