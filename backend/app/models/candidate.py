"""Candidate model for recruitment management."""

from datetime import datetime
from typing import TYPE_CHECKING, Final, override

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from typing_extensions import override

from app.core.database import Base

if TYPE_CHECKING:
    from .interview import Interview
    from .job_posting import JobPosting
    from .offer import Offer


class Candidate(Base):
    """Candidate model for recruitment management."""

    __tablename__: Final[str] = "candidates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # Application details
    position: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="applied", nullable=False)
    experience_years: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Skills and qualifications
    skills: Mapped[str] = mapped_column(
        Text, nullable=False, default="[]"
    )  # JSON string
    resume_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    # Relationships
    job_postings: Mapped[list["JobPosting"]] = relationship("JobPosting", back_populates="candidates")  # type: ignore[reportUndefinedVariable]
    interviews: Mapped[list["Interview"]] = relationship("Interview", back_populates="candidate")  # type: ignore[reportUndefinedVariable]
    offers: Mapped[list["Offer"]] = relationship("Offer", back_populates="candidate")  # type: ignore[reportUndefinedVariable]

    @property
    def full_name(self) -> str:
        """Get the full name of the candidate."""
        return f"{self.first_name} {self.last_name}"

    @property
    def skills_list(self) -> list[str]:
        """Get skills as a list."""
        import json

        try:
            result = json.loads(self.skills)
            if isinstance(result, list):
                return result
            return []
        except (json.JSONDecodeError, TypeError):
            return []

    @skills_list.setter
    def skills_list(self, value: list[str]) -> None:
        """Set skills from a list."""
        import json

        self.skills = json.dumps(value)

    @override
    def __repr__(self) -> str:
        return f"<Candidate(id={self.id}, name='{self.full_name}', position='{self.position}')>"
