"""Interview model for recruitment management."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.core.database import Base

if TYPE_CHECKING:
    from typing import Final

    from typing_extensions import override


class Interview(Base):
    """Interview model for recruitment management."""

    __tablename__: Final[str] = "interviews"

    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Interview details
    candidate_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("candidates.id"), nullable=False
    )
    interviewer_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("employees.id"), nullable=False
    )

    # Interview information
    interview_type: Mapped[str] = mapped_column(
        String(50), default="phone", nullable=False
    )  # phone, video, in-person, technical
    scheduled_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    duration_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)

    # Interview status
    status: Mapped[str] = mapped_column(
        String(50), default="scheduled", nullable=False
    )  # scheduled, completed, cancelled, no-show

    # Interview results
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 1-10
    recommendation: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )  # hire, reject, maybe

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
    candidate: Mapped["Candidate"] = relationship("Candidate", back_populates="interviews")  # type: ignore
    interviewer: Mapped["Employee"] = relationship("Employee", back_populates="interviews")  # type: ignore

    @override
    def __repr__(self) -> str:
        """String representation of the interview."""
        return f"<Interview(id={self.id}, candidate_id={self.candidate_id}, type='{self.interview_type}')>"

    @property
    def is_completed(self) -> bool:
        """Check if interview is completed."""
        return self.status == "completed"

    @property
    def is_scheduled(self) -> bool:
        """Check if interview is scheduled."""
        return self.status == "scheduled"
