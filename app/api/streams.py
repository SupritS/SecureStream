"""Streaming and WebRTC signaling API endpoints."""
from fastapi import APIRouter, HTTPException, status
from uuid import UUID
import uuid
from app.schemas.stream import (
    StreamCreate,
    StreamResponse,
    WebRTCOffer,
    WebRTCAnswer,
    ICECandidate,
    StreamSessionCreate,
    StreamSessionResponse
)
from app.api.cameras import get_db_optional
from app.api.helpers import (
    get_or_create_camera_from_storage,
    get_stream_from_storage,
    create_stream_in_storage,
    update_stream_live_status_in_storage,
    create_stream_session_in_storage,
    end_stream_session_in_storage
)
from app.services.media_service import media_service
from app.services.signaling_service import signaling_service
from app.websocket.manager import websocket_manager
from app.core.events import Event, EventType, create_event

router = APIRouter(prefix="/streams", tags=["streams"])


@router.post("/create", response_model=StreamResponse, status_code=status.HTTP_201_CREATED)
async def create_stream(
    stream_data: StreamCreate
) -> StreamResponse:
    """
    Create a new stream for a camera.
    
    Args:
        stream_data: Stream creation data
        
    Returns:
        Created stream information
        
    Raises:
        HTTPException: If camera not found or stream creation fails
    """
    try:
        camera_uuid = UUID(stream_data.camera_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid camera ID format"
        )
    
    db = await get_db_optional()
    
    # Verify camera exists
    camera_dict = await get_or_create_camera_from_storage(camera_id=camera_uuid, db=db)
    if not camera_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera {stream_data.camera_id} not found"
        )
    
    # Generate unique stream key
    stream_key = f"stream_{uuid.uuid4().hex[:16]}"
    
    # Create stream in storage
    stream_dict = await create_stream_in_storage(
        camera_id=camera_uuid,
        stream_key=stream_key,
        db=db
    )
    
    # Create stream in media server
    await media_service.create_stream(
        camera_id=str(camera_dict["id"]),
        rtsp_url=camera_dict["rtsp_url"]
    )
    
    # Create signaling session
    await signaling_service.create_signaling_session(
        str(stream_dict["id"]),
        str(camera_dict["id"])
    )
    
    return StreamResponse(
        id=str(stream_dict["id"]),
        camera_id=str(stream_dict["camera_id"]),
        stream_key=stream_dict["stream_key"],
        is_live=stream_dict["is_live"],
        created_at=stream_dict["created_at"]
    )


@router.post("/{stream_id}/offer", response_model=WebRTCAnswer)
async def handle_offer(
    stream_id: str,
    offer_data: WebRTCOffer
) -> WebRTCAnswer:
    """
    Handle WebRTC offer and return answer.
    
    Args:
        stream_id: Stream identifier
        offer_data: WebRTC offer
        
    Returns:
        WebRTC answer
        
    Raises:
        HTTPException: If stream not found or offer processing fails
    """
    try:
        stream_uuid = UUID(stream_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid stream ID format"
        )
    
    db = await get_db_optional()
    stream_dict = await get_stream_from_storage(stream_id=stream_uuid, db=db)
    
    if not stream_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Stream {stream_id} not found"
        )
    
    # Process offer through signaling service
    answer = await signaling_service.handle_offer(stream_id, offer_data.offer)
    
    if not answer:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process WebRTC offer"
        )
    
    # Update stream live status
    await update_stream_live_status_in_storage(
        stream_id=stream_uuid,
        is_live=True,
        db=db
    )
    
    return WebRTCAnswer(answer=answer)


@router.post("/{stream_id}/answer")
async def handle_answer(
    stream_id: str,
    answer_data: WebRTCAnswer
) -> dict:
    """
    Handle WebRTC answer.
    
    Args:
        stream_id: Stream identifier
        answer_data: WebRTC answer
        
    Returns:
        Success confirmation
        
    Raises:
        HTTPException: If stream not found or answer processing fails
    """
    try:
        stream_uuid = UUID(stream_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid stream ID format"
        )
    
    db = await get_db_optional()
    stream_dict = await get_stream_from_storage(stream_id=stream_uuid, db=db)
    
    if not stream_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Stream {stream_id} not found"
        )
    
    # Process answer through signaling service
    success = await signaling_service.handle_answer(stream_id, answer_data.answer)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process WebRTC answer"
        )
    
    return {"message": "Answer processed successfully"}


@router.post("/{stream_id}/ice")
async def handle_ice_candidate(
    stream_id: str,
    candidate_data: ICECandidate
) -> dict:
    """
    Handle ICE candidate.
    
    Args:
        stream_id: Stream identifier
        candidate_data: ICE candidate
        
    Returns:
        Success confirmation
        
    Raises:
        HTTPException: If stream not found or ICE candidate processing fails
    """
    try:
        stream_uuid = UUID(stream_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid stream ID format"
        )
    
    db = await get_db_optional()
    stream_dict = await get_stream_from_storage(stream_id=stream_uuid, db=db)
    
    if not stream_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Stream {stream_id} not found"
        )
    
    # Process ICE candidate through signaling service
    success = await signaling_service.handle_ice_candidate(
        stream_id, 
        candidate_data.candidate
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process ICE candidate"
        )
    
    return {"message": "ICE candidate processed successfully"}


@router.post("/sessions", response_model=StreamSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_stream_session(
    session_data: StreamSessionCreate
) -> StreamSessionResponse:
    """
    Create a new stream session to track viewer connection.
    
    Args:
        session_data: Stream session creation data
        
    Returns:
        Created stream session
        
    Raises:
        HTTPException: If stream not found
    """
    try:
        stream_uuid = UUID(session_data.stream_id)
        viewer_uuid = UUID(session_data.viewer_id) if session_data.viewer_id else None
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid ID format"
        )
    
    db = await get_db_optional()
    
    # Verify stream exists
    stream_dict = await get_stream_from_storage(stream_id=stream_uuid, db=db)
    if not stream_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Stream {session_data.stream_id} not found"
        )
    
    # TODO: Verify viewer exists if viewer_id is provided
    # TODO: Add authentication/authorization checks
    
    session_dict = await create_stream_session_in_storage(
        stream_id=stream_uuid,
        viewer_id=viewer_uuid,
        db=db
    )
    
    return StreamSessionResponse(
        id=str(session_dict["id"]),
        stream_id=str(session_dict["stream_id"]),
        viewer_id=str(session_dict["viewer_id"]) if session_dict["viewer_id"] else None,
        started_at=session_dict["started_at"],
        ended_at=session_dict["ended_at"]
    )


@router.post("/sessions/{session_id}/end", response_model=StreamSessionResponse)
async def end_stream_session(
    session_id: str
) -> StreamSessionResponse:
    """
    End a stream session.
    
    Args:
        session_id: Stream session identifier
        
    Returns:
        Updated stream session
        
    Raises:
        HTTPException: If session not found
    """
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid session ID format"
        )
    
    db = await get_db_optional()
    session_dict = await end_stream_session_in_storage(
        session_id=session_uuid,
        db=db
    )
    
    if not session_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Stream session {session_id} not found"
        )
    
    return StreamSessionResponse(
        id=str(session_dict["id"]),
        stream_id=str(session_dict["stream_id"]),
        viewer_id=str(session_dict["viewer_id"]) if session_dict["viewer_id"] else None,
        started_at=session_dict["started_at"],
        ended_at=session_dict["ended_at"]
    )
