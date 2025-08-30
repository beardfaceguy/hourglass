"""Job posting model for recruitment management."""

from datetime import datetime
from typing import TYPE_CHECKING, Final, override

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from typing_extensions import override

from app.core.database import Base

if TYPE_CHECKING:
    from .candidate import Candidate
    from .employee import Employee


class JobPosting(Base):
    """Job posting model for recruitment management."""

    __tablename__: Final[str] = "job_postings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    department: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    requirements: Mapped[str] = mapped_column(Text, nullable=False)

    # Employment details
    employment_type: Mapped[str] = mapped_column(
        String(50), default="full-time", nullable=False
    )
    salary_min: Mapped[float | None] = mapped_column(Numeric(10, 2), nullable=True)
    salary_max: Mapped[float | None] = mapped_column(Numeric(10, 2), nullable=True)
    location: Mapped[str] = mapped_column(String(200), nullable=False)

    # Status and dates
    status: Mapped[str] = mapped_column(String(50), default="open", nullable=False)
    posting_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    closing_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Hiring manager
    hiring_manager_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("employees.id"), nullable=False
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    # Relationships
    hiring_manager: Mapped["Employee"] = relationship("Employee", back_populates="job_postings")  # type: ignore[reportUndefinedVariable]
    candidates: Mapped[list["Candidate"]] = relationship("Candidate", back_populates="job_postings")  # type: ignore[reportUndefinedVariable]

    @property
    def is_open(self) -> bool:
        """Check if the job posting is still open."""
        if self.status != "open":
            return False
        if self.closing_date and datetime.now() > self.closing_date:
            return False
        return True

    @property
    def salary_range(self) -> str:
        """Get formatted salary range."""
        if self.salary_min and self.salary_max:
            return f"${self.salary_min:,.0f} - ${self.salary_max:,.0f}"
        elif self.salary_min:
            return f"${self.salary_min:,.0f}+"
        elif self.salary_max:
            return f"Up to ${self.salary_max:,.0f}"
        return "Salary not specified"

    @override
    def __repr__(self) -> str:
        return f"<JobPosting(id={self.id}, title='{self.title}', department='{self.department}')>"
