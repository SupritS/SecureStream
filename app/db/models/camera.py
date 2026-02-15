"""Camera database model."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base
import enum


class CameraStatus(str, enum.Enum):
    """Camera status enumeration."""
    ONLINE = "online"
    OFFLINE = "offline"
    STREAMING = "streaming"
    ERROR = "error"


class Camera(Base):
    """Camera model."""
    __tablename__ = "cameras"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    rtsp_url = Column(String(512), nullable=False)
    location = Column(String(255), nullable=True)
    description = Column(String(1024), nullable=True)
    status = Column(SQLEnum(CameraStatus), nullable=False, default=CameraStatus.OFFLINE)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self) -> str:
        return f"<Camera(id={self.id}, name={self.name}, status={self.status})>"
