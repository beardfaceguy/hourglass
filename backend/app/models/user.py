"""User model for authentication and authorization."""

import json
from datetime import datetime
from typing import TYPE_CHECKING, Final, override

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from typing_extensions import override

from app.core.database import Base

if TYPE_CHECKING:
    from .audit import AuditLog
    from .employee import Employee


class User(Base):
    """User model for authentication and authorization."""

    __tablename__: Final[str] = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    username: Mapped[str] = mapped_column(
        String(100), unique=True, index=True, nullable=False
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="user")
    permissions: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_login: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    # Relationships
    employee: Mapped["Employee"] = relationship("Employee", back_populates="user", uselist=False)  # type: ignore[reportUndefinedVariable]
    audit_logs: Mapped[list["AuditLog"]] = relationship("AuditLog", back_populates="user")  # type: ignore[reportUndefinedVariable]

    @property
    def permissions_list(self) -> list[str]:
        """Get permissions as a list."""
        try:
            result = json.loads(self.permissions)
            if isinstance(result, list):
                return result
            return []
        except (json.JSONDecodeError, TypeError):
            return []

    @permissions_list.setter
    def permissions_list(self, value: list[str]) -> None:
        """Set permissions from a list."""
        self.permissions = json.dumps(value)

    @override
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', role='{self.role}')>"
