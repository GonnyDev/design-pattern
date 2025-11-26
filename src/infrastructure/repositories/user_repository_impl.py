from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.exc import IntegrityError

from src.domain.entities.user import User, UserStatus
from src.domain.repositories.user_repository import UserRepository
from src.infrastructure.database.models import UserModel, UserStatusEnum


class UserRepositoryImpl(UserRepository):
    """SQLAlchemy implementation of UserRepository"""

    def __init__(self, session: AsyncSession):
        self.session = session

    def _model_to_entity(self, model: UserModel) -> User:
        """Convert database model to domain entity"""
        return User(
            id=model.id,
            email=model.email,
            username=model.username,
            full_name=model.full_name,
            status=UserStatus(model.status.value),
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def _entity_to_model(self, entity: User) -> UserModel:
        """Convert domain entity to database model"""
        return UserModel(
            id=entity.id,
            email=entity.email,
            username=entity.username,
            full_name=entity.full_name,
            status=UserStatusEnum(entity.status.value),
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )

    async def create(self, user: User) -> User:
        """Create a new user"""
        try:
            model = self._entity_to_model(user)
            model.id = None  # Let database generate ID

            self.session.add(model)
            await self.session.flush()  # Get the ID
            await self.session.refresh(model)

            return self._model_to_entity(model)
        except IntegrityError as e:
            await self.session.rollback()
            raise ValueError(f"User creation failed: {str(e)}")

    async def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        stmt = select(UserModel).where(UserModel.id == user_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if model:
            return self._model_to_entity(model)
        return None

    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        stmt = select(UserModel).where(UserModel.email == email)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if model:
            return self._model_to_entity(model)
        return None

    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        stmt = select(UserModel).where(UserModel.username == username)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if model:
            return self._model_to_entity(model)
        return None

    async def get_all(self, limit: int = 10, offset: int = 0) -> List[User]:
        """Get all users with pagination"""
        stmt = select(UserModel).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        models = result.scalars().all()

        return [self._model_to_entity(model) for model in models]

    async def update(self, user: User) -> User:
        """Update existing user"""
        try:
            stmt = (
                update(UserModel)
                .where(UserModel.id == user.id)
                .values(
                    email=user.email,
                    username=user.username,
                    full_name=user.full_name,
                    status=UserStatusEnum(user.status.value),
                    updated_at=user.updated_at
                )
                .returning(UserModel)
            )

            result = await self.session.execute(stmt)
            updated_model = result.scalar_one()

            return self._model_to_entity(updated_model)
        except IntegrityError as e:
            await self.session.rollback()
            raise ValueError(f"User update failed: {str(e)}")

    async def delete(self, user_id: int) -> bool:
        """Delete user by ID"""
        stmt = delete(UserModel).where(UserModel.id == user_id)
        result = await self.session.execute(stmt)

        return result.rowcount > 0