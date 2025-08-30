"""Payroll model for payroll management."""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from sqlalchemy.types import Numeric
from typing_extensions import Final, override

from app.core.database import Base


class Payroll(Base):
    """Payroll model for payroll management."""

    __tablename__: Final[str] = "payroll"

    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Employee relationship
    employee_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("employees.id"), nullable=False
    )

    # Payroll period
    pay_period_start: Mapped[date] = mapped_column(Date, nullable=False)
    pay_period_end: Mapped[date] = mapped_column(Date, nullable=False)
    pay_date: Mapped[date] = mapped_column(Date, nullable=False)

    # Earnings
    base_salary: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    overtime_hours: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), default=0, nullable=False
    )
    overtime_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    bonus: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    commission: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=0, nullable=False
    )

    # Deductions
    federal_tax: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=0, nullable=False
    )
    state_tax: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=0, nullable=False
    )
    social_security: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=0, nullable=False
    )
    medicare: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    health_insurance: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=0, nullable=False
    )
    retirement: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=0, nullable=False
    )
    other_deductions: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=0, nullable=False
    )

    # Net pay
    gross_pay: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    total_deductions: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    net_pay: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    # Status
    status: Mapped[str] = mapped_column(
        String(50), default="pending", nullable=False
    )  # pending, processed, paid, cancelled

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    employee: Mapped["Employee"] = relationship("Employee", back_populates="payroll_records")  # type: ignore

    @override
    def __repr__(self) -> str:
        """String representation of the payroll record."""
        return f"<Payroll(id={self.id}, employee_id={self.employee_id}, net_pay={self.net_pay})>"

    @property
    def overtime_pay(self) -> Decimal:
        """Calculate overtime pay."""
        return self.overtime_hours * self.overtime_rate

    @property
    def total_earnings(self) -> Decimal:
        """Calculate total earnings."""
        return self.base_salary + self.overtime_pay + self.bonus + self.commission

    @property
    def total_taxes(self) -> Decimal:
        """Calculate total taxes."""
        return self.federal_tax + self.state_tax + self.social_security + self.medicare
