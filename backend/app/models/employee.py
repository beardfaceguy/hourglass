"""Employee model for HR employee management."""

from datetime import date, datetime
from typing import TYPE_CHECKING, Final, Optional

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from typing_extensions import override

from app.core.database import Base
from app.utils.encryption import decrypt_field, encrypt_field

if TYPE_CHECKING:
    from .i9_verification import I9Verification
    from .interview import Interview
    from .job_posting import JobPosting
    from .payroll import Payroll
    from .user import User


class Employee(Base):
    """Employee model for HR management."""

    __tablename__: Final[str] = "employees"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    employee_id: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False
    )

    # Personal information (encrypted)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # Employment details
    department: Mapped[str] = mapped_column(String(100), nullable=False)
    position: Mapped[str] = mapped_column(String(100), nullable=False)
    hire_date: Mapped[date] = mapped_column(Date, nullable=False)
    termination_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    salary: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    hourly_rate: Mapped[Optional[float]] = mapped_column(Numeric(8, 2), nullable=True)

    # Employment status
    employment_status: Mapped[str] = mapped_column(
        String(50), default="active", nullable=False
    )
    is_full_time: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Additional information (encrypted)
    date_of_birth: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    emergency_contact: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    emergency_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # Manager relationship
    manager_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("employees.id"), nullable=True
    )

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="employee", uselist=False)  # type: ignore[reportUndefinedVariable]
    payroll_records: Mapped[list["Payroll"]] = relationship("Payroll", back_populates="employee")  # type: ignore[reportUndefinedVariable]
    job_postings: Mapped[list["JobPosting"]] = relationship("JobPosting", back_populates="hiring_manager")  # type: ignore[reportUndefinedVariable]
    interviews: Mapped[list["Interview"]] = relationship("Interview", back_populates="interviewer")  # type: ignore[reportUndefinedVariable]
    i9_verifications: Mapped[list["I9Verification"]] = relationship("I9Verification", back_populates="employee")  # type: ignore[reportUndefinedVariable]

    # Self-referencing relationship for manager
    manager: Mapped["Employee | None"] = relationship(
        "Employee", remote_side=[id], back_populates="direct_reports"
    )
    direct_reports: Mapped[list["Employee"]] = relationship(
        "Employee", back_populates="manager"
    )

    @property
    def full_name(self) -> str:
        """Get the full name of the employee."""
        return f"{self.first_name} {self.last_name}"

    @property
    def years_of_service(self) -> float:
        """Calculate years of service."""
        if self.hire_date:
            delta = datetime.now().date() - self.hire_date
            return delta.days / 365.25
        return 0.0

    @property
    def is_manager(self) -> bool:
        """Check if employee is a manager."""
        return len(self.direct_reports) > 0

    def encrypt_sensitive_data(self) -> None:
        """Encrypt sensitive fields before saving."""
        if self.phone:
            self.phone = encrypt_field(self.phone)
        if self.address:
            self.address = encrypt_field(self.address)
        if self.emergency_contact:
            self.emergency_contact = encrypt_field(self.emergency_contact)
        if self.emergency_phone:
            self.emergency_phone = encrypt_field(self.emergency_phone)

    def decrypt_sensitive_data(self) -> None:
        """Decrypt sensitive fields after loading."""
        if self.phone:
            self.phone = decrypt_field(self.phone)
        if self.address:
            self.address = decrypt_field(self.address)
        if self.emergency_contact:
            self.emergency_contact = decrypt_field(self.emergency_contact)
        if self.emergency_phone:
            self.emergency_phone = decrypt_field(self.emergency_phone)

    @override
    def __repr__(self) -> str:
        return f"<Employee(id={self.id}, name='{self.full_name}', position='{self.position}')>"
