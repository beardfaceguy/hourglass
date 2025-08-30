"""I-9 employment eligibility verification service."""

from datetime import date, datetime
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.i9_verification import I9Verification
from app.services.everify_service import EVerifyService


class I9Service:
    """Service for I-9 employment eligibility verification."""

    def __init__(self, db: Session):
        """Initialize I-9 service."""
        self.db = db
        self.everify_service = EVerifyService()

    def create_verification(
        self, employee_id: int, verification_data: Dict
    ) -> I9Verification:
        """Create a new I-9 verification.

        Args:
            employee_id: Employee's database ID.
            verification_data: I-9 verification data.

        Returns:
            Created I-9 verification instance.

        Raises:
            ValueError: If validation fails.
        """
        # Validate required fields
        required_fields = ["first_name", "last_name", "hire_date"]
        for field in required_fields:
            if not verification_data.get(field):
                raise ValueError(f"Required field '{field}' is missing")

        # Validate documents
        is_valid, error_message = self.everify_service.validate_documents(
            verification_data
        )
        if not is_valid:
            raise ValueError(f"Document validation failed: {error_message}")

        # Create I-9 verification instance
        verification = I9Verification(
            employee_id=employee_id,
            first_name=verification_data["first_name"],
            last_name=verification_data["last_name"],
            middle_initial=verification_data.get("middle_initial"),
            maiden_name=verification_data.get("maiden_name"),
            address=verification_data.get("address"),
            city=verification_data.get("city"),
            state=verification_data.get("state"),
            zip_code=verification_data.get("zip_code"),
            date_of_birth=verification_data.get("date_of_birth"),
            ssn=verification_data.get("ssn"),
            email=verification_data.get("email"),
            phone=verification_data.get("phone"),
            document_a_type=verification_data.get("document_a_type"),
            document_a_number=verification_data.get("document_a_number"),
            document_a_issuer=verification_data.get("document_a_issuer"),
            document_a_expiry=verification_data.get("document_a_expiry"),
            document_b_type=verification_data.get("document_b_type"),
            document_b_number=verification_data.get("document_b_number"),
            document_b_issuer=verification_data.get("document_b_issuer"),
            document_b_expiry=verification_data.get("document_b_expiry"),
            document_c_type=verification_data.get("document_c_type"),
            document_c_number=verification_data.get("document_c_number"),
            document_c_issuer=verification_data.get("document_c_issuer"),
            document_c_expiry=verification_data.get("document_c_expiry"),
            additional_documents=verification_data.get("additional_documents"),
            hire_date=verification_data["hire_date"],
            verification_status="pending",
        )

        # Encrypt sensitive data
        verification.encrypt_sensitive_data()

        # Save to database
        self.db.add(verification)
        self.db.commit()
        self.db.refresh(verification)

        # Decrypt for response
        verification.decrypt_sensitive_data()

        return verification

    def initiate_everify(self, verification_id: int) -> Dict:
        """Initiate E-Verify case for I-9 verification.

        Args:
            verification_id: I-9 verification ID.

        Returns:
            E-Verify case response.
        """
        verification = self.get_verification(verification_id)
        if not verification:
            raise ValueError("I-9 verification not found")

        # Prepare employee data for E-Verify
        employee_data = {
            "first_name": verification.first_name,
            "last_name": verification.last_name,
            "middle_initial": verification.middle_initial,
            "date_of_birth": (
                verification.date_of_birth.isoformat()
                if verification.date_of_birth
                else None
            ),
            "ssn": verification.ssn,
            "citizenship_status": "U.S. Citizen",  # Default, should be configurable
        }

        # Initiate E-Verify case
        everify_response = self.everify_service.initiate_case(employee_data)

        if everify_response.get("status") == "success":
            # Update verification with E-Verify case number
            verification.everify_case_number = everify_response.get("case_number")
            verification.everify_status = everify_response.get("status_code")
            verification.everify_initiated_date = datetime.now()
            verification.everify_notes = everify_response.get("message")

            # Encrypt sensitive data before saving
            verification.encrypt_sensitive_data()
            self.db.commit()

            # Decrypt for response
            verification.decrypt_sensitive_data()

        return everify_response

    def get_verification(self, verification_id: int) -> Optional[I9Verification]:
        """Get I-9 verification by ID.

        Args:
            verification_id: I-9 verification ID.

        Returns:
            I-9 verification instance or None if not found.
        """
        verification = (
            self.db.query(I9Verification)
            .filter(I9Verification.id == verification_id)
            .first()
        )

        if verification:
            verification.decrypt_sensitive_data()

        return verification

    def get_verification_by_employee(
        self, employee_id: int
    ) -> Optional[I9Verification]:
        """Get I-9 verification by employee ID.

        Args:
            employee_id: Employee's database ID.

        Returns:
            I-9 verification instance or None if not found.
        """
        verification = (
            self.db.query(I9Verification)
            .filter(I9Verification.employee_id == employee_id)
            .order_by(I9Verification.created_at.desc())
            .first()
        )

        if verification:
            verification.decrypt_sensitive_data()

        return verification

    def get_all_verifications(
        self, status: Optional[str] = None
    ) -> List[I9Verification]:
        """Get all I-9 verifications with optional status filter.

        Args:
            status: Optional status filter.

        Returns:
            List of I-9 verification instances.
        """
        query = self.db.query(I9Verification)

        if status:
            query = query.filter(I9Verification.verification_status == status)

        verifications = query.all()

        for verification in verifications:
            verification.decrypt_sensitive_data()

        return verifications

    def update_verification(
        self, verification_id: int, update_data: Dict
    ) -> Optional[I9Verification]:
        """Update I-9 verification.

        Args:
            verification_id: I-9 verification ID.
            update_data: Update data.

        Returns:
            Updated I-9 verification instance or None if not found.
        """
        verification = self.get_verification(verification_id)
        if not verification:
            return None

        # Update fields
        for field, value in update_data.items():
            if hasattr(verification, field):
                setattr(verification, field, value)

        # Update timestamp
        verification.updated_at = datetime.now()

        # Encrypt sensitive data before saving
        verification.encrypt_sensitive_data()

        # Save changes
        self.db.commit()
        self.db.refresh(verification)

        # Decrypt for response
        verification.decrypt_sensitive_data()

        return verification

    def complete_verification(self, verification_id: int) -> Optional[I9Verification]:
        """Mark I-9 verification as complete.

        Args:
            verification_id: I-9 verification ID.

        Returns:
            Updated I-9 verification instance or None if not found.
        """
        verification = self.get_verification(verification_id)
        if not verification:
            return None

        # Check if E-Verify is complete
        if verification.everify_status not in [
            "employment_authorized",
            "case_in_progress",
        ]:
            raise ValueError(
                "E-Verify case must be completed before marking verification as complete"
            )

        # Update verification status
        verification.verification_status = "completed"
        verification.verification_date = date.today()
        verification.updated_at = datetime.now()

        # Encrypt sensitive data before saving
        verification.encrypt_sensitive_data()

        # Save changes
        self.db.commit()
        self.db.refresh(verification)

        # Decrypt for response
        verification.decrypt_sensitive_data()

        return verification

    def query_everify_status(self, verification_id: int) -> Dict:
        """Query current E-Verify status.

        Args:
            verification_id: I-9 verification ID.

        Returns:
            E-Verify status response.
        """
        verification = self.get_verification(verification_id)
        if not verification:
            raise ValueError("I-9 verification not found")

        if not verification.everify_case_number:
            raise ValueError("No E-Verify case number found")

        # Query E-Verify case
        everify_response = self.everify_service.query_case(
            verification.everify_case_number
        )

        if everify_response.get("status") == "success":
            # Update verification with current status
            verification.everify_status = everify_response.get("status_code")
            verification.everify_notes = everify_response.get("message")

            if everify_response.get("status_code") in [
                "employment_authorized",
                "final_nonconfirmation",
            ]:
                verification.everify_completed_date = datetime.now()

            # Encrypt sensitive data before saving
            verification.encrypt_sensitive_data()
            self.db.commit()

            # Decrypt for response
            verification.decrypt_sensitive_data()

        return everify_response

    def get_expiring_verifications(self, days_ahead: int = 30) -> List[I9Verification]:
        """Get verifications with documents expiring soon.

        Args:
            days_ahead: Number of days ahead to check.

        Returns:
            List of I-9 verifications with expiring documents.
        """
        from datetime import timedelta

        target_date = date.today() + timedelta(days=days_ahead)

        verifications = (
            self.db.query(I9Verification)
            .filter(I9Verification.verification_status == "completed")
            .all()
        )

        expiring_verifications = []

        for verification in verifications:
            verification.decrypt_sensitive_data()

            if verification.requires_reverification:
                expiring_verifications.append(verification)

        return expiring_verifications

    def get_verification_summary(self) -> Dict:
        """Get summary of all I-9 verifications.

        Returns:
            Summary statistics.
        """
        total_verifications = self.db.query(I9Verification).count()

        status_counts = {}
        for status in ["pending", "completed", "incomplete", "expired"]:
            count = (
                self.db.query(I9Verification)
                .filter(I9Verification.verification_status == status)
                .count()
            )
            status_counts[status] = count

        everify_counts = {}
        for status in [
            "pending",
            "employment_authorized",
            "tentative_nonconfirmation",
            "final_nonconfirmation",
            "case_in_progress",
        ]:
            count = (
                self.db.query(I9Verification)
                .filter(I9Verification.everify_status == status)
                .count()
            )
            everify_counts[status] = count

        # Count expiring verifications
        expiring_count = len(self.get_expiring_verifications())

        return {
            "total_verifications": total_verifications,
            "status_breakdown": status_counts,
            "everify_breakdown": everify_counts,
            "expiring_soon": expiring_count,
            "completion_rate": (
                (status_counts.get("completed", 0) / total_verifications * 100)
                if total_verifications > 0
                else 0
            ),
        }

    def generate_verification_report(self, verification_id: int) -> str:
        """Generate a human-readable verification report.

        Args:
            verification_id: I-9 verification ID.

        Returns:
            Formatted verification report.
        """
        verification = self.get_verification(verification_id)
        if not verification:
            return "Verification not found"

        report = f"""
I-9 Employment Eligibility Verification Report
============================================

Verification ID: {verification.id}
Employee ID: {verification.employee_id}
Status: {verification.verification_status}
Created: {verification.created_at.strftime('%Y-%m-%d %H:%M:%S')}

Employee Information:
- Name: {verification.first_name} {verification.last_name}
- Middle Initial: {verification.middle_initial or 'N/A'}
- Maiden Name: {verification.maiden_name or 'N/A'}
- Date of Birth: {verification.date_of_birth or 'N/A'}
- SSN: {'***-**-' + verification.ssn[-4:] if verification.ssn else 'N/A'}

Address:
- Street: {verification.address or 'N/A'}
- City: {verification.city or 'N/A'}
- State: {verification.state or 'N/A'}
- ZIP: {verification.zip_code or 'N/A'}

Contact Information:
- Email: {verification.email or 'N/A'}
- Phone: {verification.phone or 'N/A'}

Documents:
- Document A: {verification.document_a_type or 'N/A'} ({verification.document_a_number or 'N/A'})
- Document B: {verification.document_b_type or 'N/A'} ({verification.document_b_number or 'N/A'})
- Document C: {verification.document_c_type or 'N/A'} ({verification.document_c_number or 'N/A'})

E-Verify Information:
- Case Number: {verification.everify_case_number or 'N/A'}
- Status: {verification.everify_status or 'N/A'}
- Initiated: {verification.everify_initiated_date.strftime('%Y-%m-%d %H:%M:%S') if verification.everify_initiated_date else 'N/A'}
- Completed: {verification.everify_completed_date.strftime('%Y-%m-%d %H:%M:%S') if verification.everify_completed_date else 'N/A'}
- Notes: {verification.everify_notes or 'N/A'}

Dates:
- Hire Date: {verification.hire_date}
- Verification Date: {verification.verification_date or 'N/A'}
- Reverification Date: {verification.reverification_date or 'N/A'}

Status Checks:
- Complete: {'Yes' if verification.is_complete else 'No'}
- Expired: {'Yes' if verification.is_expired else 'No'}
- Requires Reverification: {'Yes' if verification.requires_reverification else 'No'}

Last Updated: {verification.updated_at.strftime('%Y-%m-%d %H:%M:%S')}
        """

        return report.strip()

    def get_compliance_alerts(self) -> List[Dict]:
        """Get compliance alerts for I-9 verifications.

        Returns:
            List of compliance alerts.
        """
        alerts = []

        # Check for incomplete verifications
        incomplete_verifications = (
            self.db.query(I9Verification)
            .filter(I9Verification.verification_status == "pending")
            .all()
        )

        for verification in incomplete_verifications:
            verification.decrypt_sensitive_data()
            days_pending = (date.today() - verification.hire_date).days

            if days_pending > 3:
                alerts.append(
                    {
                        "type": "incomplete_verification",
                        "severity": "high",
                        "message": f"I-9 verification for {verification.first_name} {verification.last_name} is incomplete after {days_pending} days",
                        "verification_id": verification.id,
                        "employee_id": verification.employee_id,
                    }
                )

        # Check for expiring documents
        expiring_verifications = self.get_expiring_verifications(days_ahead=60)

        for verification in expiring_verifications:
            alerts.append(
                {
                    "type": "expiring_documents",
                    "severity": "medium",
                    "message": f"Documents for {verification.first_name} {verification.last_name} will expire soon",
                    "verification_id": verification.id,
                    "employee_id": verification.employee_id,
                }
            )

        # Check for E-Verify issues
        everify_issues = (
            self.db.query(I9Verification)
            .filter(
                I9Verification.everify_status.in_(
                    ["tentative_nonconfirmation", "final_nonconfirmation"]
                )
            )
            .all()
        )

        for verification in everify_issues:
            verification.decrypt_sensitive_data()
            alerts.append(
                {
                    "type": "everify_issue",
                    "severity": "high",
                    "message": f"E-Verify issue for {verification.first_name} {verification.last_name}: {verification.everify_status}",
                    "verification_id": verification.id,
                    "employee_id": verification.employee_id,
                }
            )

        return alerts



