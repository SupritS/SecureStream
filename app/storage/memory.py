"""In-memory storage implementation."""
from typing import Optional, List, Dict
from uuid import UUID, uuid4
from datetime import datetime
from app.db.models.camera import CameraStatus
from app.db.models.user import UserRole


class InMemoryStorage:
    """In-memory storage for cameras, streams, and users."""
    
    def __init__(self):
        """Initialize in-memory storage."""
        self.cameras: Dict[UUID, Dict] = {}
        self.streams: Dict[UUID, Dict] = {}
        self.stream_sessions: Dict[UUID, Dict] = {}
        self.users: Dict[UUID, Dict] = {}
    
    # Camera operations
    async def create_camera(
        self,
        name: str,
        rtsp_url: str,
        location: Optional[str] = None,
        description: Optional[str] = None,
        status: CameraStatus = CameraStatus.OFFLINE
    ) -> Dict:
        """Create a camera in memory."""
        camera_id = uuid4()
        now = datetime.utcnow()
        camera = {
            "id": camera_id,
            "name": name,
            "rtsp_url": rtsp_url,
            "location": location,
            "description": description,
            "status": status,
            "created_at": now,
            "updated_at": now
        }
        self.cameras[camera_id] = camera
        return camera
    
    async def get_camera_by_id(self, camera_id: UUID) -> Optional[Dict]:
        """Get camera by ID."""
        return self.cameras.get(camera_id)
    
    async def get_all_cameras(self, skip: int = 0, limit: int = 100) -> List[Dict]:
        """Get all cameras."""
        cameras = list(self.cameras.values())
        return sorted(cameras, key=lambda x: x["created_at"], reverse=True)[skip:skip+limit]
    
    async def update_camera(
        self,
        camera_id: UUID,
        name: Optional[str] = None,
        rtsp_url: Optional[str] = None,
        location: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[CameraStatus] = None
    ) -> Optional[Dict]:
        """Update camera."""
        camera = self.cameras.get(camera_id)
        if not camera:
            return None
        
        if name is not None:
            camera["name"] = name
        if rtsp_url is not None:
            camera["rtsp_url"] = rtsp_url
        if location is not None:
            camera["location"] = location
        if description is not None:
            camera["description"] = description
        if status is not None:
            camera["status"] = status
        
        camera["updated_at"] = datetime.utcnow()
        return camera
    
    # Stream operations
    async def create_stream(
        self,
        camera_id: UUID,
        stream_key: str
    ) -> Dict:
        """Create a stream in memory."""
        stream_id = uuid4()
        now = datetime.utcnow()
        stream = {
            "id": stream_id,
            "camera_id": camera_id,
            "stream_key": stream_key,
            "is_live": False,
            "created_at": now
        }
        self.streams[stream_id] = stream
        return stream
    
    async def get_stream_by_id(self, stream_id: UUID) -> Optional[Dict]:
        """Get stream by ID."""
        return self.streams.get(stream_id)
    
    async def get_stream_by_key(self, stream_key: str) -> Optional[Dict]:
        """Get stream by stream key."""
        for stream in self.streams.values():
            if stream["stream_key"] == stream_key:
                return stream
        return None
    
    async def get_streams_by_camera(self, camera_id: UUID) -> List[Dict]:
        """Get all streams for a camera."""
        return [s for s in self.streams.values() if s["camera_id"] == camera_id]
    
    async def update_stream_live_status(
        self,
        stream_id: UUID,
        is_live: bool
    ) -> Optional[Dict]:
        """Update stream live status."""
        stream = self.streams.get(stream_id)
        if not stream:
            return None
        stream["is_live"] = is_live
        return stream
    
    # Stream session operations
    async def create_stream_session(
        self,
        stream_id: UUID,
        viewer_id: Optional[UUID] = None
    ) -> Dict:
        """Create a stream session."""
        session_id = uuid4()
        now = datetime.utcnow()
        session = {
            "id": session_id,
            "stream_id": stream_id,
            "viewer_id": viewer_id,
            "started_at": now,
            "ended_at": None
        }
        self.stream_sessions[session_id] = session
        return session
    
    async def get_stream_session_by_id(self, session_id: UUID) -> Optional[Dict]:
        """Get stream session by ID."""
        return self.stream_sessions.get(session_id)
    
    async def end_stream_session(self, session_id: UUID) -> Optional[Dict]:
        """End a stream session."""
        session = self.stream_sessions.get(session_id)
        if not session:
            return None
        session["ended_at"] = datetime.utcnow()
        return session


# Global in-memory storage instance
memory_storage = InMemoryStorage()
