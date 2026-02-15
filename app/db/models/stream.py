"""Stream and StreamSession database models."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import Base


class Stream(Base):
    """Stream model."""
    __tablename__ = "streams"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    camera_id = Column(UUID(as_uuid=True), ForeignKey("cameras.id"), nullable=False, index=True)
    stream_key = Column(String(255), unique=True, nullable=False, index=True)
    is_live = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    camera = relationship("Camera", backref="streams")
    sessions = relationship("StreamSession", back_populates="stream", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Stream(id={self.id}, camera_id={self.camera_id}, is_live={self.is_live})>"


class StreamSession(Base):
    """Stream session model for tracking viewer connections."""
    __tablename__ = "stream_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    stream_id = Column(UUID(as_uuid=True), ForeignKey("streams.id"), nullable=False, index=True)
    viewer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True)
    started_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    
    # Relationships
    stream = relationship("Stream", back_populates="sessions")
    viewer = relationship("User", backref="stream_sessions")
    
    def __repr__(self) -> str:
        return f"<StreamSession(id={self.id}, stream_id={self.stream_id}, viewer_id={self.viewer_id})>"
