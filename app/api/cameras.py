"""Camera management API endpoints."""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.camera import (
    CameraCreate, 
    CameraUpdate, 
    CameraResponse, 
)
from app.db.models.camera import CameraStatus
from app.db.session import get_db
from app.repositories.camera_repo import CameraRepository
from app.services.media_service import media_service
from app.websocket.manager import websocket_manager
from app.core.events import Event, EventType, create_event

router = APIRouter(prefix="/cameras", tags=["cameras"])


@router.post("/register", response_model=CameraResponse, status_code=status.HTTP_201_CREATED)
async def register_camera(
    camera_data: CameraCreate,
    db: AsyncSession = Depends(get_db)
) -> CameraResponse:
    """
    Register a new camera.
    
    Args:
        camera_data: Camera registration data
        db: Database session
        
    Returns:
        Registered camera information
    """
    camera = await CameraRepository.create(
        session=db,
        name=camera_data.name,
        rtsp_url=camera_data.rtsp_url,
        location=camera_data.location,
        description=camera_data.description,
        status=CameraStatus.OFFLINE
    )
    
    # Broadcast camera online event
    event = create_event(
        EventType.CAMERA_ONLINE,
        {"camera_id": str(camera.id), "name": camera.name}
    )
    await websocket_manager.broadcast_event(event)
    
    return CameraResponse(
        id=str(camera.id),
        name=camera.name,
        rtsp_url=camera.rtsp_url,
        location=camera.location,
        description=camera.description,
        status=camera.status,
        created_at=camera.created_at,
        updated_at=camera.updated_at
    )


@router.get("", response_model=List[CameraResponse])
async def list_cameras(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
) -> List[CameraResponse]:
    """
    List all registered cameras.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        db: Database session
        
    Returns:
        List of cameras
    """
    cameras = await CameraRepository.get_all(session=db, skip=skip, limit=limit)
    return [
        CameraResponse(
            id=str(cam.id),
            name=cam.name,
            rtsp_url=cam.rtsp_url,
            location=cam.location,
            description=cam.description,
            status=cam.status,
            created_at=cam.created_at,
            updated_at=cam.updated_at
        )
        for cam in cameras
    ]


@router.get("/{camera_id}", response_model=CameraResponse)
async def get_camera(
    camera_id: str,
    db: AsyncSession = Depends(get_db)
) -> CameraResponse:
    """
    Get camera by ID.
    
    Args:
        camera_id: Camera identifier
        db: Database session
        
    Returns:
        Camera information
        
    Raises:
        HTTPException: If camera not found
    """
    try:
        camera_uuid = UUID(camera_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid camera ID format"
        )
    
    camera = await CameraRepository.get_by_id(session=db, camera_id=camera_uuid)
    
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera {camera_id} not found"
        )
    
    return CameraResponse(
        id=str(camera.id),
        name=camera.name,
        rtsp_url=camera.rtsp_url,
        location=camera.location,
        description=camera.description,
        status=camera.status,
        created_at=camera.created_at,
        updated_at=camera.updated_at
    )


@router.post("/{camera_id}/start", response_model=CameraResponse)
async def start_camera(
    camera_id: str,
    db: AsyncSession = Depends(get_db)
) -> CameraResponse:
    """
    Start camera streaming.
    
    Args:
        camera_id: Camera identifier
        db: Database session
        
    Returns:
        Updated camera information
        
    Raises:
        HTTPException: If camera not found or start fails
    """
    try:
        camera_uuid = UUID(camera_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid camera ID format"
        )
    
    camera = await CameraRepository.get_by_id(session=db, camera_id=camera_uuid)
    
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera {camera_id} not found"
        )
    
    # Check if already streaming
    if camera.status == CameraStatus.STREAMING:
        return CameraResponse(
            id=str(camera.id),
            name=camera.name,
            rtsp_url=camera.rtsp_url,
            location=camera.location,
            description=camera.description,
            status=camera.status,
            created_at=camera.created_at,
            updated_at=camera.updated_at
        )
    
    # Start RTSP ingestion via media server
    # TODO: Get or create stream for this camera
    success = await media_service.start_rtsp_ingest(
        stream_id=str(camera.id),
        rtsp_url=camera.rtsp_url
    )
    
    if not success:
        camera = await CameraRepository.update(
            session=db,
            camera_id=camera_uuid,
            status=CameraStatus.ERROR
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start camera streaming"
        )
    
    camera = await CameraRepository.update(
        session=db,
        camera_id=camera_uuid,
        status=CameraStatus.STREAMING
    )
    
    # Broadcast stream started event
    event = create_event(
        EventType.STREAM_STARTED,
        {"camera_id": camera_id, "stream_id": str(camera.id)}
    )
    await websocket_manager.broadcast_event(event)
    
    return CameraResponse(
        id=str(camera.id),
        name=camera.name,
        rtsp_url=camera.rtsp_url,
        location=camera.location,
        description=camera.description,
        status=camera.status,
        created_at=camera.created_at,
        updated_at=camera.updated_at
    )


@router.post("/{camera_id}/stop", response_model=CameraResponse)
async def stop_camera(
    camera_id: str,
    db: AsyncSession = Depends(get_db)
) -> CameraResponse:
    """
    Stop camera streaming.
    
    Args:
        camera_id: Camera identifier
        db: Database session
        
    Returns:
        Updated camera information
        
    Raises:
        HTTPException: If camera not found
    """
    try:
        camera_uuid = UUID(camera_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid camera ID format"
        )
    
    camera = await CameraRepository.get_by_id(session=db, camera_id=camera_uuid)
    
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera {camera_id} not found"
        )
    
    # Stop RTSP ingestion via media server
    success = await media_service.stop_rtsp_ingest(
        stream_id=str(camera.id)
    )
    
    if success:
        camera = await CameraRepository.update(
            session=db,
            camera_id=camera_uuid,
            status=CameraStatus.ONLINE
        )
    else:
        camera = await CameraRepository.update(
            session=db,
            camera_id=camera_uuid,
            status=CameraStatus.ERROR
        )
    
    # Broadcast stream stopped event
    event = create_event(
        EventType.STREAM_STOPPED,
        {"camera_id": camera_id, "stream_id": str(camera.id)}
    )
    await websocket_manager.broadcast_event(event)
    
    return CameraResponse(
        id=str(camera.id),
        name=camera.name,
        rtsp_url=camera.rtsp_url,
        location=camera.location,
        description=camera.description,
        status=camera.status,
        created_at=camera.created_at,
        updated_at=camera.updated_at
    )
