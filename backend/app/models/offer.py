"""Offer model for recruitment management."""

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from typing_extensions import Final, override

from app.core.database import Base


class Offer(Base):
    """Offer model for recruitment management."""

    __tablename__: Final[str] = "offers"

    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Offer details
    candidate_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("candidates.id"), nullable=False
    )
    position: Mapped[str] = mapped_column(String(200), nullable=False)
    department: Mapped[str] = mapped_column(String(100), nullable=False)

    # Compensation
    salary: Mapped[int] = mapped_column(Integer, nullable=False)
    bonus: Mapped[int | None] = mapped_column(Integer, nullable=True)
    equity: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Benefits
    benefits_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)

    # Offer status
    status: Mapped[str] = mapped_column(
        String(50), default="pending", nullable=False
    )  # pending, accepted, rejected, expired

    # Offer dates
    offer_date: Mapped[date] = mapped_column(Date, nullable=False)
    response_deadline: Mapped[date | None] = mapped_column(Date, nullable=True)
    response_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    # Offer details
    offer_letter_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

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
    candidate: Mapped["Candidate"] = relationship("Candidate", back_populates="offers")  # type: ignore

    @override
    def __repr__(self) -> str:
        """String representation of the offer."""
        return f"<Offer(id={self.id}, candidate_id={self.candidate_id}, status='{self.status}')>"

    @property
    def is_accepted(self) -> bool:
        """Check if offer was accepted."""
        return self.status == "accepted"

    @property
    def is_expired(self) -> bool:
        """Check if offer has expired."""
        from datetime import date

        if self.response_deadline:
            return date.today() > self.response_deadline
        return False

    @property
    def days_until_deadline(self) -> int | None:
        """Calculate days until response deadline."""
        from datetime import date

        if self.response_deadline:
            return (self.response_deadline - date.today()).days
        return None
