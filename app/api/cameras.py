"""Camera management API endpoints."""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.camera import (
    CameraCreate, 
    CameraUpdate, 
    CameraResponse, 
)
from app.db.models.camera import CameraStatus
from app.db.session import get_db
from app.storage.manager import check_database_availability, get_storage_mode
from app.api.helpers import (
    create_camera_in_storage,
    get_all_cameras_from_storage,
    get_or_create_camera_from_storage,
    update_camera_in_storage,
    camera_dict_to_response
)
from app.services.media_service import media_service
from app.websocket.manager import websocket_manager
from app.core.events import Event, EventType, create_event

router = APIRouter(prefix="/cameras", tags=["cameras"])


async def get_db_optional() -> Optional[AsyncSession]:
    """Get database session if available, otherwise None."""
    try:
        if await check_database_availability():
            async for session in get_db():
                return session
    except Exception:
        pass
    return None


@router.post("/register", response_model=CameraResponse, status_code=status.HTTP_201_CREATED)
async def register_camera(
    camera_data: CameraCreate
) -> CameraResponse:
    """
    Register a new camera.
    
    Args:
        camera_data: Camera registration data
        
    Returns:
        Registered camera information
    """
    db = await get_db_optional()
    
    camera_dict = await create_camera_in_storage(
        name=camera_data.name,
        rtsp_url=camera_data.rtsp_url,
        location=camera_data.location,
        description=camera_data.description,
        status=CameraStatus.OFFLINE,
        db=db
    )
    
    # Broadcast camera online event
    event = create_event(
        EventType.CAMERA_ONLINE,
        {"camera_id": str(camera_dict["id"]), "name": camera_dict["name"]}
    )
    await websocket_manager.broadcast_event(event)
    
    return camera_dict_to_response(camera_dict)


@router.get("", response_model=List[CameraResponse])
async def list_cameras(
    skip: int = 0,
    limit: int = 100
) -> List[CameraResponse]:
    """
    List all registered cameras.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of cameras
    """
    db = await get_db_optional()
    cameras = await get_all_cameras_from_storage(skip=skip, limit=limit, db=db)
    return [camera_dict_to_response(cam) for cam in cameras]


@router.get("/{camera_id}", response_model=CameraResponse)
async def get_camera(
    camera_id: str
) -> CameraResponse:
    """
    Get camera by ID.
    
    Args:
        camera_id: Camera identifier
        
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
    
    db = await get_db_optional()
    camera_dict = await get_or_create_camera_from_storage(camera_id=camera_uuid, db=db)
    
    if not camera_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera {camera_id} not found"
        )
    
    return camera_dict_to_response(camera_dict)


@router.post("/{camera_id}/start", response_model=CameraResponse)
async def start_camera(
    camera_id: str
) -> CameraResponse:
    """
    Start camera streaming.
    
    Args:
        camera_id: Camera identifier
        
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
    
    db = await get_db_optional()
    camera_dict = await get_or_create_camera_from_storage(camera_id=camera_uuid, db=db)
    
    if not camera_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera {camera_id} not found"
        )
    
    # Check if already streaming
    if camera_dict["status"] == CameraStatus.STREAMING:
        return camera_dict_to_response(camera_dict)
    
    # Start RTSP ingestion via media server
    success = await media_service.start_rtsp_ingest(
        stream_id=str(camera_dict["id"]),
        rtsp_url=camera_dict["rtsp_url"]
    )
    
    if not success:
        camera_dict = await update_camera_in_storage(
            camera_id=camera_uuid,
            status=CameraStatus.ERROR,
            db=db
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start camera streaming"
        )
    
    camera_dict = await update_camera_in_storage(
        camera_id=camera_uuid,
        status=CameraStatus.STREAMING,
        db=db
    )
    
    # Broadcast stream started event
    event = create_event(
        EventType.STREAM_STARTED,
        {"camera_id": camera_id, "stream_id": str(camera_dict["id"])}
    )
    await websocket_manager.broadcast_event(event)
    
    return camera_dict_to_response(camera_dict)


@router.post("/{camera_id}/stop", response_model=CameraResponse)
async def stop_camera(
    camera_id: str
) -> CameraResponse:
    """
    Stop camera streaming.
    
    Args:
        camera_id: Camera identifier
        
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
    
    db = await get_db_optional()
    camera_dict = await get_or_create_camera_from_storage(camera_id=camera_uuid, db=db)
    
    if not camera_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera {camera_id} not found"
        )
    
    # Stop RTSP ingestion via media server
    success = await media_service.stop_rtsp_ingest(
        stream_id=str(camera_dict["id"])
    )
    
    if success:
        camera_dict = await update_camera_in_storage(
            camera_id=camera_uuid,
            status=CameraStatus.ONLINE,
            db=db
        )
    else:
        camera_dict = await update_camera_in_storage(
            camera_id=camera_uuid,
            status=CameraStatus.ERROR,
            db=db
        )
    
    # Broadcast stream stopped event
    event = create_event(
        EventType.STREAM_STOPPED,
        {"camera_id": camera_id, "stream_id": str(camera_dict["id"])}
    )
    await websocket_manager.broadcast_event(event)
    
    return camera_dict_to_response(camera_dict)


@router.get("/info/storage-mode")
async def get_storage_info() -> dict:
    """
    Get current storage mode information.
    
    Returns:
        Storage mode and availability
    """
    mode = get_storage_mode()
    db_available = await check_database_availability()
    return {
        "storage_mode": mode,
        "database_available": db_available,
        "use_database": await check_database_availability()
    }
