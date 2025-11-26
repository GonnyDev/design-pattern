from sqlalchemy.ext.asyncio import AsyncSession
from src.application.interfaces.unit_of_work import UnitOfWork


class SqlAlchemyUnitOfWork(UnitOfWork):
    """SQLAlchemy implementation of Unit of Work"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.rollback()
        else:
            await self.commit()

    async def commit(self):
        """Commit the transaction"""
        await self.session.commit()

    async def rollback(self):
        """Rollback the transaction"""
        await self.session.rollback()