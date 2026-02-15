"""User repository for database operations."""
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models.user import User, UserRole


class UserRepository:
    """Repository for user CRUD operations."""
    
    @staticmethod
    async def create(
        session: AsyncSession,
        username: str,
        password_hash: str,
        role: UserRole = UserRole.VIEWER
    ) -> User:
        """
        Create a new user.
        
        Args:
            session: Database session
            username: Username
            password_hash: Hashed password
            role: User role
            
        Returns:
            Created user
        """
        user = User(
            username=username,
            password_hash=password_hash,
            role=role
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user
    
    @staticmethod
    async def get_by_id(session: AsyncSession, user_id: UUID) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            session: Database session
            user_id: User ID
            
        Returns:
            User if found, None otherwise
        """
        result = await session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_by_username(session: AsyncSession, username: str) -> Optional[User]:
        """
        Get user by username.
        
        Args:
            session: Database session
            username: Username
            
        Returns:
            User if found, None otherwise
        """
        result = await session.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_all(session: AsyncSession, skip: int = 0, limit: int = 100) -> list[User]:
        """
        Get all users with pagination.
        
        Args:
            session: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of users
        """
        result = await session.execute(
            select(User).offset(skip).limit(limit)
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def delete(session: AsyncSession, user_id: UUID) -> bool:
        """
        Delete a user.
        
        Args:
            session: Database session
            user_id: User ID
            
        Returns:
            True if deleted, False if not found
        """
        user = await UserRepository.get_by_id(session, user_id)
        if not user:
            return False
        
        await session.delete(user)
        await session.commit()
        return True
