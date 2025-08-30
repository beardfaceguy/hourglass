"""Analytics response schemas for the HR system."""

from pydantic import BaseModel


class HiringTrendsResponse(BaseModel):
    """Schema for hiring trends response."""

    time_to_hire: int
    candidates_per_position: int
    offer_acceptance_rate: float
    department_breakdown: dict[str, int]


class TurnoverAnalysisResponse(BaseModel):
    """Schema for turnover analysis response."""

    overall_turnover_rate: float
    voluntary_turnover: float
    involuntary_turnover: float
    department_turnover: dict[str, float]


class EmployeeSatisfactionResponse(BaseModel):
    """Schema for employee satisfaction response."""

    overall_satisfaction: float
    engagement_score: float
    retention_risk: float
    department_satisfaction: dict[str, float]


class PayrollAnalyticsResponse(BaseModel):
    """Schema for payroll analytics response."""

    total_payroll: int
    average_salary: int
    salary_distribution: dict[str, int]
    overtime_costs: int

