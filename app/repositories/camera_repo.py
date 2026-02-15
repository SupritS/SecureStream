"""Camera repository for database operations."""
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models.camera import Camera, CameraStatus


class CameraRepository:
    """Repository for camera CRUD operations."""
    
    @staticmethod
    async def create(
        session: AsyncSession,
        name: str,
        rtsp_url: str,
        location: Optional[str] = None,
        description: Optional[str] = None,
        status: CameraStatus = CameraStatus.OFFLINE
    ) -> Camera:
        """
        Create a new camera.
        
        Args:
            session: Database session
            name: Camera name
            rtsp_url: RTSP URL
            location: Camera location
            description: Camera description
            status: Camera status
            
        Returns:
            Created camera
        """
        camera = Camera(
            name=name,
            rtsp_url=rtsp_url,
            location=location,
            description=description,
            status=status
        )
        session.add(camera)
        await session.commit()
        await session.refresh(camera)
        return camera
    
    @staticmethod
    async def get_by_id(session: AsyncSession, camera_id: UUID) -> Optional[Camera]:
        """
        Get camera by ID.
        
        Args:
            session: Database session
            camera_id: Camera ID
            
        Returns:
            Camera if found, None otherwise
        """
        result = await session.execute(select(Camera).where(Camera.id == camera_id))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_all(
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> list[Camera]:
        """
        Get all cameras with pagination.
        
        Args:
            session: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of cameras
        """
        result = await session.execute(
            select(Camera).offset(skip).limit(limit).order_by(Camera.created_at.desc())
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def update(
        session: AsyncSession,
        camera_id: UUID,
        name: Optional[str] = None,
        rtsp_url: Optional[str] = None,
        location: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[CameraStatus] = None
    ) -> Optional[Camera]:
        """
        Update a camera.
        
        Args:
            session: Database session
            camera_id: Camera ID
            name: New name
            rtsp_url: New RTSP URL
            location: New location
            description: New description
            status: New status
            
        Returns:
            Updated camera if found, None otherwise
        """
        camera = await CameraRepository.get_by_id(session, camera_id)
        if not camera:
            return None
        
        if name is not None:
            camera.name = name
        if rtsp_url is not None:
            camera.rtsp_url = rtsp_url
        if location is not None:
            camera.location = location
        if description is not None:
            camera.description = description
        if status is not None:
            camera.status = status
        
        await session.commit()
        await session.refresh(camera)
        return camera
    
    @staticmethod
    async def delete(session: AsyncSession, camera_id: UUID) -> bool:
        """
        Delete a camera.
        
        Args:
            session: Database session
            camera_id: Camera ID
            
        Returns:
            True if deleted, False if not found
        """
        camera = await CameraRepository.get_by_id(session, camera_id)
        if not camera:
            return False
        
        await session.delete(camera)
        await session.commit()
        return True
