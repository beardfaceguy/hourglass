"""E-Verify service for employment eligibility verification."""

import hashlib
import hmac
import json
import os
import time
from datetime import date, datetime
from typing import Dict, Tuple

import requests


class EVerifyService:
    """Service for E-Verify integration."""

    def __init__(self):
        """Initialize E-Verify service."""
        # In production, these would come from environment variables
        self.api_base_url = os.getenv("EVERIFY_API_URL", "https://api.everify.dhs.gov")
        self.client_id = os.getenv("EVERIFY_CLIENT_ID", "test_client")
        self.client_secret = os.getenv("EVERIFY_CLIENT_SECRET", "test_secret")
        self.employer_id = os.getenv("EVERIFY_EMPLOYER_ID", "test_employer")
        self.worksite_id = os.getenv("EVERIFY_WORKSITE_ID", "test_worksite")

        # Test mode flag
        self.test_mode = os.getenv("EVERIFY_TEST_MODE", "true").lower() == "true"

    def _generate_signature(self, payload: str, timestamp: str) -> str:
        """Generate HMAC signature for API requests.

        Args:
            payload: Request payload.
            timestamp: Request timestamp.

        Returns:
            HMAC signature.
        """
        message = f"{timestamp}{payload}"
        signature = hmac.new(
            self.client_secret.encode(), message.encode(), hashlib.sha256
        ).hexdigest()
        return signature

    def _make_request(self, endpoint: str, data: Dict, method: str = "POST") -> Dict:
        """Make authenticated request to E-Verify API.

        Args:
            endpoint: API endpoint.
            data: Request data.
            method: HTTP method.

        Returns:
            API response.
        """
        timestamp = str(int(time.time()))
        payload = json.dumps(data, sort_keys=True)
        signature = self._generate_signature(payload, timestamp)

        headers = {
            "Content-Type": "application/json",
            "X-EVerify-Client-ID": self.client_id,
            "X-EVerify-Timestamp": timestamp,
            "X-EVerify-Signature": signature,
            "X-EVerify-Employer-ID": self.employer_id,
            "X-EVerify-Worksite-ID": self.worksite_id,
        }

        if self.test_mode:
            # Return mock response for testing
            return self._get_mock_response(endpoint, data)

        try:
            url = f"{self.api_base_url}{endpoint}"
            response = requests.request(
                method=method, url=url, headers=headers, data=payload, timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            # Log error and return error response
            print(f"E-Verify API error: {e}")
            return {"status": "error", "error": str(e), "case_number": None}

    def _get_mock_response(self, endpoint: str, data: Dict) -> Dict:
        """Get mock response for testing purposes.

        Args:
            endpoint: API endpoint.
            data: Request data.

        Returns:
            Mock API response.
        """
        if "initiate" in endpoint:
            # Mock case initiation
            case_number = f"TEST{int(time.time())}"
            return {
                "status": "success",
                "case_number": case_number,
                "status_code": "employment_authorized",
                "message": "Mock E-Verify case initiated successfully",
            }
        elif "query" in endpoint:
            # Mock case query
            return {
                "status": "success",
                "case_number": data.get("case_number", "UNKNOWN"),
                "status_code": "employment_authorized",
                "message": "Mock E-Verify case query successful",
            }
        else:
            return {"status": "error", "error": "Unknown endpoint", "case_number": None}

    def initiate_case(self, employee_data: Dict) -> Dict:
        """Initiate a new E-Verify case.

        Args:
            employee_data: Employee information for verification.

        Returns:
            E-Verify case response.
        """
        # Prepare data for E-Verify
        everify_data = {
            "employee": {
                "first_name": employee_data.get("first_name"),
                "last_name": employee_data.get("last_name"),
                "middle_initial": employee_data.get("middle_initial"),
                "date_of_birth": employee_data.get("date_of_birth"),
                "ssn": employee_data.get("ssn"),
                "citizenship_status": employee_data.get(
                    "citizenship_status", "U.S. Citizen"
                ),
                "alien_number": employee_data.get("alien_number"),
                "i94_number": employee_data.get("i94_number"),
                "passport_number": employee_data.get("passport_number"),
                "passport_country": employee_data.get("passport_country"),
            },
            "employer": {
                "employer_id": self.employer_id,
                "worksite_id": self.worksite_id,
            },
            "case_type": "initial",
            "initiation_date": date.today().isoformat(),
        }

        return self._make_request("/v1/cases/initiate", everify_data)

    def query_case(self, case_number: str) -> Dict:
        """Query an existing E-Verify case.

        Args:
            case_number: E-Verify case number.

        Returns:
            Case status response.
        """
        query_data = {
            "case_number": case_number,
            "employer_id": self.employer_id,
        }

        return self._make_request("/v1/cases/query", query_data)

    def close_case(self, case_number: str, final_result: str) -> Dict:
        """Close an E-Verify case.

        Args:
            case_number: E-Verify case number.
            final_result: Final case result.

        Returns:
            Case closure response.
        """
        close_data = {
            "case_number": case_number,
            "employer_id": self.employer_id,
            "final_result": final_result,
            "closure_date": date.today().isoformat(),
        }

        return self._make_request("/v1/cases/close", close_data)

    def get_case_history(self, case_number: str) -> Dict:
        """Get case history and timeline.

        Args:
            case_number: E-Verify case number.

        Returns:
            Case history response.
        """
        history_data = {
            "case_number": case_number,
            "employer_id": self.employer_id,
        }

        return self._make_request("/v1/cases/history", history_data)

    def validate_documents(self, documents: Dict) -> Tuple[bool, str]:
        """Validate I-9 documents for E-Verify submission.

        Args:
            documents: Document information.

        Returns:
            Tuple of (is_valid, error_message).
        """
        errors = []

        # Check required documents
        if not documents.get("document_a_type"):
            errors.append("Document A (List A) is required")

        if not documents.get("document_a_number"):
            errors.append("Document A number is required")

        if not documents.get("document_a_issuer"):
            errors.append("Document A issuer is required")

        # Check document expiry dates
        today = date.today()

        for doc_type in ["document_a", "document_b", "document_c"]:
            expiry_key = f"{doc_type}_expiry"
            if documents.get(expiry_key):
                try:
                    expiry_date = datetime.strptime(
                        documents[expiry_key], "%Y-%m-%d"
                    ).date()
                    if expiry_date < today:
                        errors.append(
                            f"{doc_type.replace('_', ' ').title()} has expired"
                        )
                except ValueError:
                    errors.append(
                        f"Invalid expiry date for {doc_type.replace('_', ' ').title()}"
                    )

        # Check SSN format
        ssn = documents.get("ssn", "")
        if ssn and not self._validate_ssn_format(ssn):
            errors.append("Invalid SSN format")

        return len(errors) == 0, "; ".join(errors)

    def _validate_ssn_format(self, ssn: str) -> bool:
        """Validate SSN format.

        Args:
            ssn: Social Security Number.

        Returns:
            True if valid format.
        """
        # Remove any non-digit characters
        ssn_clean = "".join(filter(str.isdigit, ssn))

        # Check length
        if len(ssn_clean) != 9:
            return False

        # Check for invalid patterns
        invalid_patterns = [
            "000000000",
            "111111111",
            "222222222",
            "333333333",
            "444444444",
            "555555555",
            "666666666",
            "777777777",
            "888888888",
            "999999999",
            "123456789",
            "987654321",
        ]

        if ssn_clean in invalid_patterns:
            return False

        # Check first three digits (area number)
        area = int(ssn_clean[:3])
        if area == 0 or area == 666 or area > 899:
            return False

        # Check middle two digits (group number)
        group = int(ssn_clean[3:5])
        if group == 0:
            return False

        # Check last four digits (serial number)
        serial = int(ssn_clean[5:])
        if serial == 0:
            return False

        return True

    def get_verification_requirements(self, citizenship_status: str) -> Dict:
        """Get verification requirements based on citizenship status.

        Args:
            citizenship_status: Employee's citizenship status.

        Returns:
            Required documents and verification steps.
        """
        requirements = {
            "U.S. Citizen": {
                "required_documents": ["List A", "List B + List C"],
                "everify_required": True,
                "additional_steps": [],
            },
            "U.S. National": {
                "required_documents": ["List A", "List B + List C"],
                "everify_required": True,
                "additional_steps": [],
            },
            "Lawful Permanent Resident": {
                "required_documents": ["List A", "List B + List C"],
                "everify_required": True,
                "additional_steps": ["Verify alien number"],
            },
            "Alien Authorized to Work": {
                "required_documents": ["List A", "List B + List C"],
                "everify_required": True,
                "additional_steps": ["Verify work authorization document expiry"],
            },
            "Asylee": {
                "required_documents": ["List A", "List B + List C"],
                "everify_required": True,
                "additional_steps": ["Verify asylum status"],
            },
            "Refugee": {
                "required_documents": ["List A", "List B + List C"],
                "everify_required": True,
                "additional_steps": ["Verify refugee status"],
            },
        }

        return requirements.get(
            citizenship_status,
            {
                "required_documents": ["List A", "List B + List C"],
                "everify_required": True,
                "additional_steps": ["Contact HR for guidance"],
            },
        )

    def generate_case_report(self, case_data: Dict) -> str:
        """Generate a human-readable case report.

        Args:
            case_data: E-Verify case data.

        Returns:
            Formatted case report.
        """
        report = f"""
E-Verify Case Report
===================

Case Number: {case_data.get('case_number', 'N/A')}
Status: {case_data.get('status_code', 'N/A')}
Initiation Date: {case_data.get('initiation_date', 'N/A')}

Employee Information:
- Name: {case_data.get('employee', {}).get('first_name', 'N/A')} {case_data.get('employee', {}).get('last_name', 'N/A')}
- Date of Birth: {case_data.get('employee', {}).get('date_of_birth', 'N/A')}
- Citizenship: {case_data.get('employee', {}).get('citizenship_status', 'N/A')}

Case Details:
- Type: {case_data.get('case_type', 'N/A')}
- Employer ID: {case_data.get('employer', {}).get('employer_id', 'N/A')}
- Worksite ID: {case_data.get('employer', {}).get('worksite_id', 'N/A')}

Status: {case_data.get('status', 'N/A')}
Message: {case_data.get('message', 'N/A')}
        """

        return report.strip()



