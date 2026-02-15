"""Pydantic schemas for stream management and WebRTC signaling."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime


class StreamCreate(BaseModel):
    """Schema for creating a new stream."""
    camera_id: str = Field(..., description="Camera ID to stream from")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "camera_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }
    )


class StreamResponse(BaseModel):
    """Schema for stream response."""
    id: str
    camera_id: str
    stream_key: str
    is_live: bool
    created_at: datetime
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "660e8400-e29b-41d4-a716-446655440000",
                "camera_id": "550e8400-e29b-41d4-a716-446655440000",
                "stream_key": "stream_key_123",
                "is_live": True,
                "created_at": "2024-01-01T00:00:00Z"
            }
        }
    )


class StreamSessionCreate(BaseModel):
    """Schema for creating a stream session."""
    stream_id: str = Field(..., description="Stream ID")
    viewer_id: Optional[str] = Field(None, description="Viewer user ID")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "stream_id": "660e8400-e29b-41d4-a716-446655440000",
                "viewer_id": "770e8400-e29b-41d4-a716-446655440000"
            }
        }
    )


class StreamSessionResponse(BaseModel):
    """Schema for stream session response."""
    id: str
    stream_id: str
    viewer_id: Optional[str]
    started_at: datetime
    ended_at: Optional[datetime]
    
    model_config = ConfigDict(
        from_attributes=True
    )


class WebRTCOffer(BaseModel):
    """Schema for WebRTC offer."""
    offer: Dict[str, Any] = Field(..., description="SDP offer")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "offer": {
                    "type": "offer",
                    "sdp": "v=0\r\no=- 123456789 123456789 IN IP4 127.0.0.1\r\n..."
                }
            }
        }
    )


class WebRTCAnswer(BaseModel):
    """Schema for WebRTC answer."""
    answer: Dict[str, Any] = Field(..., description="SDP answer")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "answer": {
                    "type": "answer",
                    "sdp": "v=0\r\no=- 987654321 987654321 IN IP4 127.0.0.1\r\n..."
                }
            }
        }
    )


class ICECandidate(BaseModel):
    """Schema for ICE candidate."""
    candidate: Dict[str, Any] = Field(..., description="ICE candidate")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "candidate": {
                    "candidate": "candidate:1 1 UDP 2130706431 192.168.1.100 54321 typ host",
                    "sdpMLineIndex": 0,
                    "sdpMid": "0"
                }
            }
        }
    )