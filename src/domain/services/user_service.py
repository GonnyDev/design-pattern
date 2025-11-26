from typing import Optional
from src.domain.entities.user import User, UserStatus
from src.domain.repositories.user_repository import UserRepository


class UserDomainService:
    """Domain service for User business rules"""

    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def is_email_available(self, email: str, exclude_user_id: Optional[int] = None) -> bool:
        """Check if email is available for use"""
        existing_user = await self.user_repository.get_by_email(email)
        if existing_user is None:
            return True

        if exclude_user_id and existing_user.id == exclude_user_id:
            return True

        return False

    async def is_username_available(self, username: str, exclude_user_id: Optional[int] = None) -> bool:
        """Check if username is available for use"""
        existing_user = await self.user_repository.get_by_username(username)
        if existing_user is None:
            return True

        if exclude_user_id and existing_user.id == exclude_user_id:
            return True

        return False

    def validate_user_creation(self, user: User) -> bool:
        """Validate user data for creation"""
        if not user.email or "@" not in user.email:
            raise ValueError("Invalid email format")

        if not user.username or len(user.username) < 3:
            raise ValueError("Username must be at least 3 characters long")

        if not user.full_name or len(user.full_name.strip()) == 0:
            raise ValueError("Full name is required")

        return True

    def can_user_be_deleted(self, user: User) -> bool:
        """Check if user can be safely deleted"""
        # Add business rules for user deletion
        # For example, check if user has pending orders, active subscriptions, etc.
        return user.status != UserStatus.ACTIVE