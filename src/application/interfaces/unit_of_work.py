from abc import ABC, abstractmethod
from typing import Any


class UnitOfWork(ABC):
    """Unit of Work pattern interface"""

    @abstractmethod
    async def __aenter__(self):
        pass

    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass

    @abstractmethod
    async def commit(self):
        """Commit the transaction"""
        pass

    @abstractmethod
    async def rollback(self):
        """Rollback the transaction"""
        pass