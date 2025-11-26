from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from enum import Enum


class UserStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


@dataclass
class User:
    id: Optional[int]
    email: str
    username: str
    full_name: str
    status: UserStatus
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.updated_at is None:
            self.updated_at = datetime.utcnow()

    def activate(self):
        """Activate the user"""
        self.status = UserStatus.ACTIVE
        self.updated_at = datetime.utcnow()

    def deactivate(self):
        """Deactivate the user"""
        self.status = UserStatus.INACTIVE
        self.updated_at = datetime.utcnow()

    def suspend(self):
        """Suspend the user"""
        self.status = UserStatus.SUSPENDED
        self.updated_at = datetime.utcnow()

    def is_active(self) -> bool:
        """Check if user is active"""
        return self.status == UserStatus.ACTIVE