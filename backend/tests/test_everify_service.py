"""Tests for E-Verify service."""

from unittest.mock import MagicMock, patch

from app.services.everify_service import EVerifyService


class TestEVerifyService:
    """Test the EVerifyService class."""

    def test_init_with_defaults(self):
        """Test initialization with default values."""
        service = EVerifyService()

        assert service.api_base_url == "https://api.everify.dhs.gov"
        assert service.client_id == "test_client"
        assert service.client_secret == "test_secret"
        assert service.employer_id == "test_employer"
        assert service.worksite_id == "test_worksite"
        assert service.test_mode is True

    @patch.dict(
        "os.environ",
        {
            "EVERIFY_API_URL": "https://custom.api.com",
            "EVERIFY_CLIENT_ID": "custom_client",
            "EVERIFY_CLIENT_SECRET": "custom_secret",
            "EVERIFY_EMPLOYER_ID": "custom_employer",
            "EVERIFY_WORKSITE_ID": "custom_worksite",
            "EVERIFY_TEST_MODE": "false",
        },
    )
    def test_init_with_environment_variables(self):
        """Test initialization with environment variables."""
        service = EVerifyService()

        assert service.api_base_url == "https://custom.api.com"
        assert service.client_id == "custom_client"
        assert service.client_secret == "custom_secret"
        assert service.employer_id == "custom_employer"
        assert service.worksite_id == "custom_worksite"
        assert service.test_mode is False

    def test_generate_signature(self):
        """Test HMAC signature generation."""
        service = EVerifyService()
        payload = '{"test": "data"}'
        timestamp = "1234567890"

        signature = service._generate_signature(payload, timestamp)

        assert isinstance(signature, str)
        assert len(signature) == 64  # SHA-256 hex digest length

    def test_generate_signature_consistency(self):
        """Test that same payload and timestamp generate same signature."""
        service = EVerifyService()
        payload = '{"test": "data"}'
        timestamp = "1234567890"

        signature1 = service._generate_signature(payload, timestamp)
        signature2 = service._generate_signature(payload, timestamp)

        assert signature1 == signature2

    def test_generate_signature_different_payloads(self):
        """Test that different payloads generate different signatures."""
        service = EVerifyService()
        timestamp = "1234567890"

        signature1 = service._generate_signature('{"test": "data1"}', timestamp)
        signature2 = service._generate_signature('{"test": "data2"}', timestamp)

        assert signature1 != signature2

    def test_make_request_test_mode(self):
        """Test API request in test mode."""
        service = EVerifyService()
        service.test_mode = True

        data = {"test": "data"}
        response = service._make_request("/test", data)

        assert "status" in response
        assert "case_number" in response

    @patch("requests.request")
    def test_make_request_production_mode_success(self, mock_request):
        """Test successful API request in production mode."""
        service = EVerifyService()
        service.test_mode = False

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "status": "success",
            "case_number": "TEST123",
        }
        mock_response.raise_for_status.return_value = None
        mock_request.return_value = mock_response

        data = {"test": "data"}
        response = service._make_request("/test", data)

        assert response["status"] == "success"
        assert response["case_number"] == "TEST123"
        mock_request.assert_called_once()

    @patch("requests.request")
    def test_make_request_production_mode_error(self, mock_request):
        """Test API request error handling in production mode."""
        service = EVerifyService()
        service.test_mode = False

        mock_request.side_effect = Exception("Network error")

        data = {"test": "data"}
        response = service._make_request("/test", data)

        assert response["status"] == "error"
        assert "Network error" in response["error"]

    def test_get_mock_response_initiate(self):
        """Test mock response for case initiation."""
        service = EVerifyService()
        data = {"employee": {"first_name": "John"}}

        response = service._get_mock_response("/v1/cases/initiate", data)

        assert response["status"] == "success"
        assert response["case_number"].startswith("TEST")
        assert response["status_code"] == "employment_authorized"

    def test_get_mock_response_query(self):
        """Test mock response for case query."""
        service = EVerifyService()
        data = {"case_number": "TEST123"}

        response = service._get_mock_response("/v1/cases/query", data)

        assert response["status"] == "success"
        assert response["case_number"] == "TEST123"
        assert response["status_code"] == "employment_authorized"

    def test_get_mock_response_unknown_endpoint(self):
        """Test mock response for unknown endpoint."""
        service = EVerifyService()
        data = {"test": "data"}

        response = service._get_mock_response("/unknown/endpoint", data)

        assert response["status"] == "error"
        assert "Unknown endpoint" in response["error"]

    def test_initiate_case(self):
        """Test case initiation."""
        service = EVerifyService()
        employee_data = {
            "first_name": "John",
            "last_name": "Doe",
            "middle_initial": "A",
            "date_of_birth": "1990-01-01",
            "ssn": "123-45-6789",
            "citizenship_status": "U.S. Citizen",
        }

        with patch.object(service, "_make_request") as mock_request:
            mock_request.return_value = {
                "status": "success",
                "case_number": "TEST123",
                "status_code": "employment_authorized",
            }

            response = service.initiate_case(employee_data)

            assert response["status"] == "success"
            assert response["case_number"] == "TEST123"
            mock_request.assert_called_once()

    def test_query_case(self):
        """Test case query."""
        service = EVerifyService()
        case_number = "TEST123"

        with patch.object(service, "_make_request") as mock_request:
            mock_request.return_value = {
                "status": "success",
                "case_number": case_number,
                "status_code": "employment_authorized",
            }

            response = service.query_case(case_number)

            assert response["status"] == "success"
            assert response["case_number"] == case_number
            mock_request.assert_called_once()

    def test_close_case(self):
        """Test case closure."""
        service = EVerifyService()
        case_number = "TEST123"
        final_result = "employment_authorized"

        with patch.object(service, "_make_request") as mock_request:
            mock_request.return_value = {
                "status": "success",
                "case_number": case_number,
                "message": "Case closed successfully",
            }

            response = service.close_case(case_number, final_result)

            assert response["status"] == "success"
            assert response["case_number"] == case_number
            mock_request.assert_called_once()

    def test_get_case_history(self):
        """Test case history retrieval."""
        service = EVerifyService()
        case_number = "TEST123"

        with patch.object(service, "_make_request") as mock_request:
            mock_request.return_value = {
                "status": "success",
                "case_number": case_number,
                "history": [],
            }

            response = service.get_case_history(case_number)

            assert response["status"] == "success"
            assert response["case_number"] == case_number
            mock_request.assert_called_once()

    def test_validate_documents_success(self):
        """Test successful document validation."""
        service = EVerifyService()
        documents = {
            "document_a_type": "U.S. Passport",
            "document_a_number": "123456789",
            "document_a_issuer": "U.S. Department of State",
            "document_a_expiry": "2030-01-01",
            "ssn": "123-45-6789",
        }

        is_valid, error_message = service.validate_documents(documents)

        assert is_valid is True
        assert error_message == ""

    def test_validate_documents_missing_required(self):
        """Test document validation with missing required fields."""
        service = EVerifyService()
        documents = {
            "document_a_type": "U.S. Passport",
            # Missing document_a_number and document_a_issuer
            "ssn": "123-45-6789",
        }

        is_valid, error_message = service.validate_documents(documents)

        assert is_valid is False
        assert "Document A number is required" in error_message
        assert "Document A issuer is required" in error_message

    def test_validate_documents_expired(self):
        """Test document validation with expired documents."""
        service = EVerifyService()
        documents = {
            "document_a_type": "U.S. Passport",
            "document_a_number": "123456789",
            "document_a_issuer": "U.S. Department of State",
            "document_a_expiry": "2020-01-01",  # Expired
            "ssn": "123-45-6789",
        }

        is_valid, error_message = service.validate_documents(documents)

        assert is_valid is False
        assert "Document A has expired" in error_message

    def test_validate_ssn_format_valid(self):
        """Test valid SSN format validation."""
        service = EVerifyService()

        valid_ssns = ["123-45-6789", "123456789", "123 45 6789"]

        for ssn in valid_ssns:
            assert service._validate_ssn_format(ssn) is True

    def test_validate_ssn_format_invalid(self):
        """Test invalid SSN format validation."""
        service = EVerifyService()

        invalid_ssns = [
            "123-45-678",  # Too short
            "123-45-67890",  # Too long
            "000-00-0000",  # All zeros
            "111-11-1111",  # All ones
            "666-66-6666",  # Area 666
            "999-99-9999",  # Area > 899
            "123-00-4567",  # Group 00
            "123-45-0000",  # Serial 0000
        ]

        for ssn in invalid_ssns:
            assert service._validate_ssn_format(ssn) is False

    def test_get_verification_requirements(self):
        """Test verification requirements for different citizenship statuses."""
        service = EVerifyService()

        # Test U.S. Citizen
        requirements = service.get_verification_requirements("U.S. Citizen")
        assert requirements["everify_required"] is True
        assert "List A" in requirements["required_documents"]

        # Test Lawful Permanent Resident
        requirements = service.get_verification_requirements(
            "Lawful Permanent Resident"
        )
        assert requirements["everify_required"] is True
        assert "Verify alien number" in requirements["additional_steps"]

        # Test unknown status
        requirements = service.get_verification_requirements("Unknown Status")
        assert requirements["everify_required"] is True
        assert "Contact HR for guidance" in requirements["additional_steps"]

    def test_generate_case_report(self):
        """Test case report generation."""
        service = EVerifyService()
        case_data = {
            "case_number": "TEST123",
            "status_code": "employment_authorized",
            "initiation_date": "2024-01-01",
            "employee": {
                "first_name": "John",
                "last_name": "Doe",
                "date_of_birth": "1990-01-01",
                "citizenship_status": "U.S. Citizen",
            },
            "employer": {"employer_id": "EMP001", "worksite_id": "WS001"},
            "case_type": "initial",
            "status": "success",
            "message": "Case completed successfully",
        }

        report = service.generate_case_report(case_data)

        assert "TEST123" in report
        assert "John Doe" in report
        assert "U.S. Citizen" in report
        assert "employment_authorized" in report
        assert "EMP001" in report


class TestEVerifyServiceIntegration:
    """Integration tests for E-Verify service."""

    def test_complete_workflow(self):
        """Test complete E-Verify workflow."""
        service = EVerifyService()

        # 1. Initiate case
        employee_data = {
            "first_name": "Jane",
            "last_name": "Smith",
            "middle_initial": "B",
            "date_of_birth": "1985-05-15",
            "ssn": "987-65-4321",
            "citizenship_status": "U.S. Citizen",
        }

        with patch.object(service, "_make_request") as mock_request:
            # Mock case initiation
            mock_request.return_value = {
                "status": "success",
                "case_number": "TEST456",
                "status_code": "employment_authorized",
                "message": "Case initiated successfully",
            }

            initiate_response = service.initiate_case(employee_data)
            assert initiate_response["status"] == "success"
            case_number = initiate_response["case_number"]

            # 2. Query case
            mock_request.return_value = {
                "status": "success",
                "case_number": case_number,
                "status_code": "employment_authorized",
                "message": "Case query successful",
            }

            query_response = service.query_case(case_number)
            assert query_response["status"] == "success"

            # 3. Close case
            mock_request.return_value = {
                "status": "success",
                "case_number": case_number,
                "message": "Case closed successfully",
            }

            close_response = service.close_case(case_number, "employment_authorized")
            assert close_response["status"] == "success"

            # 4. Get case history
            mock_request.return_value = {
                "status": "success",
                "case_number": case_number,
                "history": ["Case initiated", "Case completed"],
            }

            history_response = service.get_case_history(case_number)
            assert history_response["status"] == "success"

    def test_error_handling_workflow(self):
        """Test error handling in E-Verify workflow."""
        service = EVerifyService()
        service.test_mode = False

        with patch.object(service, "_make_request") as mock_request:
            # Mock network error
            mock_request.side_effect = Exception("Connection timeout")

            employee_data = {"first_name": "Test", "last_name": "User"}
            response = service.initiate_case(employee_data)

            assert response["status"] == "error"
            assert "Connection timeout" in response["error"]
            assert response["case_number"] is None

    def test_document_validation_edge_cases(self):
        """Test edge cases in document validation."""
        service = EVerifyService()

        # Test with empty documents
        empty_docs = {}
        is_valid, error_message = service.validate_documents(empty_docs)
        assert is_valid is False
        assert "Document A (List A) is required" in error_message

        # Test with None values
        none_docs = {
            "document_a_type": None,
            "document_a_number": None,
            "document_a_issuer": None,
        }
        is_valid, error_message = service.validate_documents(none_docs)
        assert is_valid is False

        # Test with invalid date formats
        invalid_date_docs = {
            "document_a_type": "U.S. Passport",
            "document_a_number": "123456789",
            "document_a_issuer": "U.S. Department of State",
            "document_a_expiry": "invalid-date",
        }
        is_valid, error_message = service.validate_documents(invalid_date_docs)
        assert is_valid is False
        assert "Invalid expiry date" in error_message



