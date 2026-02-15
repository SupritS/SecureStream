"""Pydantic schemas for camera management."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from app.db.models.camera import CameraStatus


class CameraCreate(BaseModel):
    """Schema for camera registration."""
    name: str = Field(..., min_length=1, max_length=255)
    rtsp_url: str = Field(..., description="RTSP stream URL")
    location: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Front Door Camera",
                "rtsp_url": "rtsp://192.168.1.100:554/stream1",
                "location": "Building A - Entrance",
                "description": "Main entrance surveillance camera"
            }
        }


class CameraUpdate(BaseModel):
    """Schema for camera updates."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    rtsp_url: Optional[str] = None
    location: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None


class CameraResponse(BaseModel):
    """Schema for camera response."""
    id: str
    name: str
    rtsp_url: str
    location: Optional[str]
    description: Optional[str]
    status: CameraStatus
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "name": "Front Door Camera",
                "rtsp_url": "rtsp://192.168.1.100:554/stream1",
                "location": "Building A - Entrance",
                "description": "Main entrance surveillance camera",
                "status": "online",
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z"
            }
        }
    )