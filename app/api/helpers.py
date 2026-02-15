"""Helper functions for API endpoints."""
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.storage.manager import check_database_availability, memory_storage
from app.repositories.camera_repo import CameraRepository
from app.repositories.stream_repo import StreamRepository, StreamSessionRepository
from app.db.models.camera import CameraStatus
from app.schemas.camera import CameraResponse


async def get_or_create_camera_from_storage(
    camera_id: UUID,
    db: Optional[AsyncSession] = None
):
    """Get camera from database or memory storage."""
    if db is not None and await check_database_availability():
        return await CameraRepository.get_by_id(session=db, camera_id=camera_id)
    else:
        return await memory_storage.get_camera_by_id(camera_id)


async def create_camera_in_storage(
    name: str,
    rtsp_url: str,
    location: Optional[str] = None,
    description: Optional[str] = None,
    status: CameraStatus = CameraStatus.OFFLINE,
    db: Optional[AsyncSession] = None
):
    """Create camera in database or memory storage."""
    if db is not None and await check_database_availability():
        camera = await CameraRepository.create(
            session=db,
            name=name,
            rtsp_url=rtsp_url,
            location=location,
            description=description,
            status=status
        )
        return {
            "id": camera.id,
            "name": camera.name,
            "rtsp_url": camera.rtsp_url,
            "location": camera.location,
            "description": camera.description,
            "status": camera.status,
            "created_at": camera.created_at,
            "updated_at": camera.updated_at
        }
    else:
        return await memory_storage.create_camera(
            name=name,
            rtsp_url=rtsp_url,
            location=location,
            description=description,
            status=status
        )


async def get_all_cameras_from_storage(
    skip: int = 0,
    limit: int = 100,
    db: Optional[AsyncSession] = None
):
    """Get all cameras from database or memory storage."""
    if db is not None and await check_database_availability():
        cameras = await CameraRepository.get_all(session=db, skip=skip, limit=limit)
        return [
            {
                "id": cam.id,
                "name": cam.name,
                "rtsp_url": cam.rtsp_url,
                "location": cam.location,
                "description": cam.description,
                "status": cam.status,
                "created_at": cam.created_at,
                "updated_at": cam.updated_at
            }
            for cam in cameras
        ]
    else:
        return await memory_storage.get_all_cameras(skip=skip, limit=limit)


async def update_camera_in_storage(
    camera_id: UUID,
    name: Optional[str] = None,
    rtsp_url: Optional[str] = None,
    location: Optional[str] = None,
    description: Optional[str] = None,
    status: Optional[CameraStatus] = None,
    db: Optional[AsyncSession] = None
):
    """Update camera in database or memory storage."""
    if db is not None and await check_database_availability():
        camera = await CameraRepository.update(
            session=db,
            camera_id=camera_id,
            name=name,
            rtsp_url=rtsp_url,
            location=location,
            description=description,
            status=status
        )
        if camera:
            return {
                "id": camera.id,
                "name": camera.name,
                "rtsp_url": camera.rtsp_url,
                "location": camera.location,
                "description": camera.description,
                "status": camera.status,
                "created_at": camera.created_at,
                "updated_at": camera.updated_at
            }
        return None
    else:
        return await memory_storage.update_camera(
            camera_id=camera_id,
            name=name,
            rtsp_url=rtsp_url,
            location=location,
            description=description,
            status=status
        )


def camera_dict_to_response(camera_dict: dict) -> CameraResponse:
    """Convert camera dictionary to CameraResponse."""
    return CameraResponse(
        id=str(camera_dict["id"]),
        name=camera_dict["name"],
        rtsp_url=camera_dict["rtsp_url"],
        location=camera_dict.get("location"),
        description=camera_dict.get("description"),
        status=camera_dict["status"],
        created_at=camera_dict["created_at"],
        updated_at=camera_dict["updated_at"]
    )


async def get_stream_from_storage(
    stream_id: UUID,
    db: Optional[AsyncSession] = None
):
    """Get stream from database or memory storage."""
    if db is not None and await check_database_availability():
        stream = await StreamRepository.get_by_id(session=db, stream_id=stream_id)
        if stream:
            return {
                "id": stream.id,
                "camera_id": stream.camera_id,
                "stream_key": stream.stream_key,
                "is_live": stream.is_live,
                "created_at": stream.created_at
            }
        return None
    else:
        return await memory_storage.get_stream_by_id(stream_id)


async def create_stream_in_storage(
    camera_id: UUID,
    stream_key: str,
    db: Optional[AsyncSession] = None
):
    """Create stream in database or memory storage."""
    if db is not None and await check_database_availability():
        stream = await StreamRepository.create(
            session=db,
            camera_id=camera_id,
            stream_key=stream_key
        )
        return {
            "id": stream.id,
            "camera_id": stream.camera_id,
            "stream_key": stream.stream_key,
            "is_live": stream.is_live,
            "created_at": stream.created_at
        }
    else:
        return await memory_storage.create_stream(
            camera_id=camera_id,
            stream_key=stream_key
        )


async def update_stream_live_status_in_storage(
    stream_id: UUID,
    is_live: bool,
    db: Optional[AsyncSession] = None
):
    """Update stream live status in database or memory storage."""
    if db is not None and await check_database_availability():
        stream = await StreamRepository.update_live_status(
            session=db,
            stream_id=stream_id,
            is_live=is_live
        )
        if stream:
            return {
                "id": stream.id,
                "camera_id": stream.camera_id,
                "stream_key": stream.stream_key,
                "is_live": stream.is_live,
                "created_at": stream.created_at
            }
        return None
    else:
        return await memory_storage.update_stream_live_status(
            stream_id=stream_id,
            is_live=is_live
        )


async def create_stream_session_in_storage(
    stream_id: UUID,
    viewer_id: Optional[UUID] = None,
    db: Optional[AsyncSession] = None
):
    """Create stream session in database or memory storage."""
    if db is not None and await check_database_availability():
        session = await StreamSessionRepository.create(
            session=db,
            stream_id=stream_id,
            viewer_id=viewer_id
        )
        return {
            "id": session.id,
            "stream_id": session.stream_id,
            "viewer_id": session.viewer_id,
            "started_at": session.started_at,
            "ended_at": session.ended_at
        }
    else:
        return await memory_storage.create_stream_session(
            stream_id=stream_id,
            viewer_id=viewer_id
        )


async def end_stream_session_in_storage(
    session_id: UUID,
    db: Optional[AsyncSession] = None
):
    """End stream session in database or memory storage."""
    if db is not None and await check_database_availability():
        session = await StreamSessionRepository.end_session(
            session=db,
            session_id=session_id
        )
        if session:
            return {
                "id": session.id,
                "stream_id": session.stream_id,
                "viewer_id": session.viewer_id,
                "started_at": session.started_at,
                "ended_at": session.ended_at
            }
        return None
    else:
        return await memory_storage.end_stream_session(session_id)
