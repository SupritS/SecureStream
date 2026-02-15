"""Event system for broadcasting camera and stream events."""
from enum import Enum
from typing import Any, Dict
from datetime import datetime
from pydantic import BaseModel


class EventType(str, Enum):
    """Event types for WebSocket broadcasting."""
    CAMERA_ONLINE = "camera.online"
    CAMERA_OFFLINE = "camera.offline"
    STREAM_STARTED = "stream.started"
    STREAM_STOPPED = "stream.stopped"
    STREAM_ERROR = "stream.error"


class Event(BaseModel):
    """Event model for WebSocket broadcasting."""
    type: EventType
    timestamp: datetime
    data: Dict[str, Any]
    
    class Config:
        json_schema_extra = {
            "example": {
                "type": "camera.online",
                "timestamp": "2024-01-01T00:00:00Z",
                "data": {"camera_id": "cam_123"}
            }
        }


def create_event(event_type: EventType, data: Dict[str, Any]) -> Event:
    """Create an event with current timestamp."""
    return Event(
        type=event_type,
        timestamp=datetime.utcnow(),
        data=data
    )
