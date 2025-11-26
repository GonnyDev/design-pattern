from typing import List, Optional
from dataclasses import dataclass

from src.domain.entities.user import User, UserStatus
from src.domain.repositories.user_repository import UserRepository
from src.domain.services.user_service import UserDomainService
from src.application.interfaces.unit_of_work import UnitOfWork


@dataclass
class CreateUserCommand:
    email: str
    username: str
    full_name: str


@dataclass
class UpdateUserCommand:
    user_id: int
    email: Optional[str] = None
    username: Optional[str] = None
    full_name: Optional[str] = None


class UserUseCases:
    """Application layer use cases for User"""

    def __init__(
        self,
        user_repository: UserRepository,
        user_domain_service: UserDomainService,
        unit_of_work: UnitOfWork
    ):
        self.user_repository = user_repository
        self.user_domain_service = user_domain_service
        self.unit_of_work = unit_of_work

    async def create_user(self, command: CreateUserCommand) -> User:
        """Create a new user"""
        async with self.unit_of_work:
            # Check if email is available
            if not await self.user_domain_service.is_email_available(command.email):
                raise ValueError("Email is already in use")

            # Check if username is available
            if not await self.user_domain_service.is_username_available(command.username):
                raise ValueError("Username is already in use")

            # Create user entity
            user = User(
                id=None,
                email=command.email,
                username=command.username,
                full_name=command.full_name,
                status=UserStatus.ACTIVE
            )

            # Validate user data
            self.user_domain_service.validate_user_creation(user)

            # Save user
            created_user = await self.user_repository.create(user)
            await self.unit_of_work.commit()

            return created_user

    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return await self.user_repository.get_by_id(user_id)

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return await self.user_repository.get_by_email(email)

    async def update_user(self, command: UpdateUserCommand) -> User:
        """Update existing user"""
        async with self.unit_of_work:
            user = await self.user_repository.get_by_id(command.user_id)
            if not user:
                raise ValueError("User not found")

            # Update fields if provided
            if command.email:
                if not await self.user_domain_service.is_email_available(command.email, user.id):
                    raise ValueError("Email is already in use")
                user.email = command.email

            if command.username:
                if not await self.user_domain_service.is_username_available(command.username, user.id):
                    raise ValueError("Username is already in use")
                user.username = command.username

            if command.full_name:
                user.full_name = command.full_name

            # Update user
            updated_user = await self.user_repository.update(user)
            await self.unit_of_work.commit()

            return updated_user

    async def activate_user(self, user_id: int) -> User:
        """Activate user"""
        async with self.unit_of_work:
            user = await self.user_repository.get_by_id(user_id)
            if not user:
                raise ValueError("User not found")

            user.activate()
            updated_user = await self.user_repository.update(user)
            await self.unit_of_work.commit()

            return updated_user

    async def deactivate_user(self, user_id: int) -> User:
        """Deactivate user"""
        async with self.unit_of_work:
            user = await self.user_repository.get_by_id(user_id)
            if not user:
                raise ValueError("User not found")

            user.deactivate()
            updated_user = await self.user_repository.update(user)
            await self.unit_of_work.commit()

            return updated_user

    async def delete_user(self, user_id: int) -> bool:
        """Delete user"""
        async with self.unit_of_work:
            user = await self.user_repository.get_by_id(user_id)
            if not user:
                raise ValueError("User not found")

            if not self.user_domain_service.can_user_be_deleted(user):
                raise ValueError("User cannot be deleted")

            result = await self.user_repository.delete(user_id)
            await self.unit_of_work.commit()

            return result

    async def get_all_users(self, limit: int = 10, offset: int = 0) -> List[User]:
        """Get all users with pagination"""
        return await self.user_repository.get_all(limit=limit, offset=offset)