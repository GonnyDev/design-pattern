from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.connection import DatabaseConnection
from src.infrastructure.repositories.user_repository_impl import UserRepositoryImpl
from src.infrastructure.database.unit_of_work_impl import SqlAlchemyUnitOfWork
from src.domain.services.user_service import UserDomainService
from src.application.use_cases.user_use_cases import UserUseCases
from config.settings import get_settings


# Database connection singleton
_db_connection = None


def get_database_connection() -> DatabaseConnection:
    """Get database connection singleton"""
    global _db_connection
    if _db_connection is None:
        settings = get_settings()
        _db_connection = DatabaseConnection(settings.database_url)
    return _db_connection


async def get_database_session() -> AsyncSession:
    """Get database session"""
    db_connection = get_database_connection()
    async for session in db_connection.get_session():
        yield session


async def get_user_repository(
    session: AsyncSession = Depends(get_database_session)
) -> UserRepositoryImpl:
    """Get user repository instance"""
    return UserRepositoryImpl(session)


async def get_unit_of_work(
    session: AsyncSession = Depends(get_database_session)
) -> SqlAlchemyUnitOfWork:
    """Get unit of work instance"""
    return SqlAlchemyUnitOfWork(session)


async def get_user_domain_service(
    user_repository: UserRepositoryImpl = Depends(get_user_repository)
) -> UserDomainService:
    """Get user domain service instance"""
    return UserDomainService(user_repository)


async def get_user_use_cases(
    user_repository: UserRepositoryImpl = Depends(get_user_repository),
    user_domain_service: UserDomainService = Depends(get_user_domain_service),
    unit_of_work: SqlAlchemyUnitOfWork = Depends(get_unit_of_work)
) -> UserUseCases:
    """Get user use cases instance"""
    return UserUseCases(user_repository, user_domain_service, unit_of_work)