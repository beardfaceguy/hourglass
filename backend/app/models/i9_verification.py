"""I-9 employment eligibility verification model."""

from datetime import date, datetime
from typing import TYPE_CHECKING, Final, Optional

from sqlalchemy import (
    JSON,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from typing_extensions import override

from app.core.database import Base
from app.utils.encryption import decrypt_field, encrypt_field

if TYPE_CHECKING:
    from .employee import Employee


class I9Verification(Base):
    """I-9 employment eligibility verification model."""

    __tablename__: Final[str] = "i9_verifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Employee relationship
    employee_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("employees.id"), nullable=False, index=True
    )

    # Section 1: Employee Information and Attestation
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    middle_initial: Mapped[Optional[str]] = mapped_column(String(1), nullable=True)
    maiden_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Address (encrypted)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String(2), nullable=True)
    zip_code: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)

    # Date of birth (encrypted)
    date_of_birth: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    # Social Security Number (encrypted)
    ssn: Mapped[Optional[str]] = mapped_column(String(11), nullable=True)

    # Email and phone (encrypted)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # Section 2: Employer Review and Verification
    # Document A (List A - establishes both identity and employment authorization)
    document_a_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    document_a_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    document_a_issuer: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    document_a_expiry: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    # Document B (List B - establishes identity only)
    document_b_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    document_b_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    document_b_issuer: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    document_b_expiry: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    # Document C (List C - establishes employment authorization only)
    document_c_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    document_c_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    document_c_issuer: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    document_c_expiry: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    # Additional identity documents (encrypted)
    additional_documents: Mapped[Optional[str]] = mapped_column(JSON, nullable=True)

    # E-Verify Integration
    everify_case_number: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True, unique=True
    )
    everify_status: Mapped[Optional[str]] = mapped_column(
        Enum(
            "pending",
            "employment_authorized",
            "tentative_nonconfirmation",
            "final_nonconfirmation",
            "case_in_progress",
            name="everify_status_enum",
        ),
        nullable=True,
    )
    everify_initiated_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    everify_completed_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    everify_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Verification status
    verification_status: Mapped[str] = mapped_column(
        Enum(
            "pending",
            "completed",
            "incomplete",
            "expired",
            name="verification_status_enum",
        ),
        default="pending",
        nullable=False,
    )

    # Dates
    hire_date: Mapped[date] = mapped_column(Date, nullable=False)
    verification_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    reverification_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    # Relationships
    employee: Mapped["Employee"] = relationship(
        "Employee", back_populates="i9_verifications"
    )

    def encrypt_sensitive_data(self) -> None:
        """Encrypt sensitive fields before saving."""
        if self.address:
            self.address = encrypt_field(self.address)
        if self.ssn:
            self.ssn = encrypt_field(self.ssn)
        if self.email:
            self.email = encrypt_field(self.email)
        if self.phone:
            self.phone = encrypt_field(self.phone)
        if self.additional_documents:
            # Encrypt JSON string representation
            import json

            doc_str = json.dumps(self.additional_documents)
            encrypted_docs = encrypt_field(doc_str)
            self.additional_documents = {"encrypted_data": encrypted_docs}

    def decrypt_sensitive_data(self) -> None:
        """Decrypt sensitive fields after loading."""
        if self.address:
            self.address = decrypt_field(self.address)
        if self.ssn:
            self.ssn = decrypt_field(self.ssn)
        if self.email:
            self.email = decrypt_field(self.email)
        if self.phone:
            self.phone = decrypt_field(self.phone)
        if self.additional_documents and isinstance(self.additional_documents, dict):
            if "encrypted_data" in self.additional_documents:
                import json

                encrypted_docs = self.additional_documents["encrypted_data"]
                decrypted_docs = decrypt_field(encrypted_docs)
                try:
                    self.additional_documents = json.loads(decrypted_docs)
                except json.JSONDecodeError:
                    self.additional_documents = {}

    @property
    def is_complete(self) -> bool:
        """Check if I-9 verification is complete."""
        return self.verification_status == "completed" and self.everify_status in [
            "employment_authorized",
            "case_in_progress",
        ]

    @property
    def is_expired(self) -> bool:
        """Check if I-9 verification has expired (3 years from hire date)."""
        if not self.hire_date:
            return False
        expiry_date = (
            self.hire_date
            + date.today().replace(year=date.today().year + 3)
            - date.today()
        )
        return date.today() > expiry_date

    @property
    def requires_reverification(self) -> bool:
        """Check if I-9 requires reverification (expired documents)."""
        today = date.today()

        # Check Document A expiry
        if self.document_a_expiry and self.document_a_expiry < today:
            return True

        # Check Document B expiry
        if self.document_b_expiry and self.document_b_expiry < today:
            return True

        # Check Document C expiry
        if self.document_c_expiry and self.document_c_expiry < today:
            return True

        return False

    @override
    def __repr__(self) -> str:
        return f"<I9Verification(id={self.id}, employee_id={self.employee_id}, status='{self.verification_status}')>"



