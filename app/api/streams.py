"""Streaming and WebRTC signaling API endpoints."""
from fastapi import APIRouter, HTTPException, status, Depends
from uuid import UUID
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.stream import (
    StreamCreate,
    StreamResponse,
    WebRTCOffer,
    WebRTCAnswer,
    ICECandidate,
    StreamSessionCreate,
    StreamSessionResponse
)
from app.db.session import get_db
from app.repositories.camera_repo import CameraRepository
from app.repositories.stream_repo import StreamRepository, StreamSessionRepository
from app.services.media_service import media_service
from app.services.signaling_service import signaling_service
from app.websocket.manager import websocket_manager
from app.core.events import Event, EventType, create_event

router = APIRouter(prefix="/streams", tags=["streams"])


@router.post("/create", response_model=StreamResponse, status_code=status.HTTP_201_CREATED)
async def create_stream(
    stream_data: StreamCreate,
    db: AsyncSession = Depends(get_db)
) -> StreamResponse:
    """
    Create a new stream for a camera.
    
    Args:
        stream_data: Stream creation data
        db: Database session
        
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
    
    # Verify camera exists
    camera = await CameraRepository.get_by_id(session=db, camera_id=camera_uuid)
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera {stream_data.camera_id} not found"
        )
    
    # Generate unique stream key
    stream_key = f"stream_{uuid.uuid4().hex[:16]}"
    
    # Create stream in database
    stream = await StreamRepository.create(
        session=db,
        camera_id=camera_uuid,
        stream_key=stream_key
    )
    
    # Create stream in media server
    media_stream = await media_service.create_stream(
        camera_id=str(camera.id),
        rtsp_url=camera.rtsp_url
    )
    
    # Create signaling session
    await signaling_service.create_signaling_session(
        str(stream.id),
        str(camera.id)
    )
    
    return StreamResponse(
        id=str(stream.id),
        camera_id=str(stream.camera_id),
        stream_key=stream.stream_key,
        is_live=stream.is_live,
        created_at=stream.created_at
    )


@router.post("/{stream_id}/offer", response_model=WebRTCAnswer)
async def handle_offer(
    stream_id: str,
    offer_data: WebRTCOffer,
    db: AsyncSession = Depends(get_db)
) -> WebRTCAnswer:
    """
    Handle WebRTC offer and return answer.
    
    Args:
        stream_id: Stream identifier
        offer_data: WebRTC offer
        db: Database session
        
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
    
    stream = await StreamRepository.get_by_id(session=db, stream_id=stream_uuid)
    
    if not stream:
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
    await StreamRepository.update_live_status(
        session=db,
        stream_id=stream_uuid,
        is_live=True
    )
    
    return WebRTCAnswer(answer=answer)


@router.post("/{stream_id}/answer")
async def handle_answer(
    stream_id: str,
    answer_data: WebRTCAnswer,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """
    Handle WebRTC answer.
    
    Args:
        stream_id: Stream identifier
        answer_data: WebRTC answer
        db: Database session
        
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
    
    stream = await StreamRepository.get_by_id(session=db, stream_id=stream_uuid)
    
    if not stream:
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
    candidate_data: ICECandidate,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """
    Handle ICE candidate.
    
    Args:
        stream_id: Stream identifier
        candidate_data: ICE candidate
        db: Database session
        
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
    
    stream = await StreamRepository.get_by_id(session=db, stream_id=stream_uuid)
    
    if not stream:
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
    session_data: StreamSessionCreate,
    db: AsyncSession = Depends(get_db)
) -> StreamSessionResponse:
    """
    Create a new stream session to track viewer connection.
    
    Args:
        session_data: Stream session creation data
        db: Database session
        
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
    
    # Verify stream exists
    stream = await StreamRepository.get_by_id(session=db, stream_id=stream_uuid)
    if not stream:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Stream {session_data.stream_id} not found"
        )
    
    # TODO: Verify viewer exists if viewer_id is provided
    # TODO: Add authentication/authorization checks
    
    stream_session = await StreamSessionRepository.create(
        session=db,
        stream_id=stream_uuid,
        viewer_id=viewer_uuid
    )
    
    return StreamSessionResponse(
        id=str(stream_session.id),
        stream_id=str(stream_session.stream_id),
        viewer_id=str(stream_session.viewer_id) if stream_session.viewer_id else None,
        started_at=stream_session.started_at,
        ended_at=stream_session.ended_at
    )


@router.post("/sessions/{session_id}/end", response_model=StreamSessionResponse)
async def end_stream_session(
    session_id: str,
    db: AsyncSession = Depends(get_db)
) -> StreamSessionResponse:
    """
    End a stream session.
    
    Args:
        session_id: Stream session identifier
        db: Database session
        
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
    
    stream_session = await StreamSessionRepository.end_session(
        session=db,
        session_id=session_uuid
    )
    
    if not stream_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Stream session {session_id} not found"
        )
    
    return StreamSessionResponse(
        id=str(stream_session.id),
        stream_id=str(stream_session.stream_id),
        viewer_id=str(stream_session.viewer_id) if stream_session.viewer_id else None,
        started_at=stream_session.started_at,
        ended_at=stream_session.ended_at
    )
