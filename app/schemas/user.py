"""Pydantic schemas for user management."""
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from app.db.models.user import UserRole


class UserCreate(BaseModel):
    """Schema for user creation."""
    username: str = Field(..., min_length=1, max_length=255)
    password: str = Field(..., min_length=1)
    role: UserRole = Field(default=UserRole.VIEWER)
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "username": "john_doe",
                "password": "secure_password",
                "role": "viewer"
            }
        }
    )


class UserRead(BaseModel):
    """Schema for user read operations."""
    id: str
    username: str
    role: UserRole
    created_at: datetime
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "username": "john_doe",
                "role": "viewer",
                "created_at": "2024-01-01T00:00:00Z"
            }
        }
    )
