"""Analytics endpoints for HR insights."""

from fastapi import APIRouter

from app.schemas.analytics import (
    EmployeeSatisfactionResponse,
    HiringTrendsResponse,
    PayrollAnalyticsResponse,
    TurnoverAnalysisResponse,
)

router = APIRouter()


@router.get("/hiring-trends", response_model=HiringTrendsResponse)
async def get_hiring_trends() -> HiringTrendsResponse:
    """Get hiring trends analysis."""
    # Mock data - replace with actual analytics logic
    return HiringTrendsResponse(
        total_hires=45,
        hires_by_month={
            "January": 8,
            "February": 12,
            "March": 15,
            "April": 10,
        },
        top_departments=["Engineering", "Sales", "Marketing"],
        average_time_to_hire=28,
    )


@router.get("/turnover-analysis", response_model=TurnoverAnalysisResponse)
async def get_turnover_analysis() -> TurnoverAnalysisResponse:
    """Get employee turnover analysis."""
    # Mock data - replace with actual analytics logic
    return TurnoverAnalysisResponse(
        total_turnover=12,
        turnover_rate=0.08,
        turnover_by_department={
            "Engineering": 0.05,
            "Sales": 0.12,
            "Marketing": 0.10,
        },
        average_tenure=3.2,
    )


@router.get("/employee-satisfaction", response_model=EmployeeSatisfactionResponse)
async def get_employee_satisfaction() -> EmployeeSatisfactionResponse:
    """Get employee satisfaction metrics."""
    # Mock data - replace with actual analytics logic
    return EmployeeSatisfactionResponse(
        overall_satisfaction=4.2,
        satisfaction_by_department={
            "Engineering": 4.5,
            "Sales": 3.8,
            "Marketing": 4.1,
        },
        top_concerns=["Work-life balance", "Career growth", "Compensation"],
        survey_participation_rate=0.85,
    )


@router.get("/payroll-analytics", response_model=PayrollAnalyticsResponse)
async def get_payroll_analytics() -> PayrollAnalyticsResponse:
    """Get payroll analytics and insights."""
    # Mock data - replace with actual analytics logic
    return PayrollAnalyticsResponse(
        total_payroll=1250000,
        average_salary=65000,
        salary_by_department={
            "Engineering": 85000,
            "Sales": 55000,
            "Marketing": 60000,
        },
        overtime_costs=45000,
        benefits_costs=180000,
    )
