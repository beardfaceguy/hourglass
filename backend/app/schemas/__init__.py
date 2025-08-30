"""Pydantic schemas for API request/response models."""

from .analytics import (  # type: ignore[reportMissingImports]
    EmployeeSatisfactionResponse,
    HiringTrendsResponse,
    PayrollAnalyticsResponse,
    TurnoverAnalysisResponse,
)
from .auth import LoginRequest, LoginResponse, UserResponse  # type: ignore[reportMissingImports]
from .candidates import (  # type: ignore[reportMissingImports]
    CandidateListResponse,
    CandidateResponse,
)
from .employees import (  # type: ignore[reportMissingImports]
    EmployeeCreateRequest,
    EmployeeResponse,
    EmployeeUpdateRequest,
)
from .payroll import PayrollRecordResponse  # type: ignore[reportMissingImports]

__all__ = [
    "LoginRequest",
    "LoginResponse",
    "UserResponse",
    "HiringTrendsResponse",
    "TurnoverAnalysisResponse",
    "EmployeeSatisfactionResponse",
    "PayrollAnalyticsResponse",
    "CandidateResponse",
    "CandidateListResponse",
    "EmployeeResponse",
    "EmployeeCreateRequest",
    "EmployeeUpdateRequest",
    "PayrollRecordResponse",
]
