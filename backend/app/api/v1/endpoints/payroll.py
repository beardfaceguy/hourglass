"""Payroll management endpoints."""

from fastapi import APIRouter, HTTPException

from app.schemas.payroll import PayrollRecordResponse

router = APIRouter()


@router.get("/", response_model=list[PayrollRecordResponse])
async def get_payroll_records() -> list[PayrollRecordResponse]:
    """Get all payroll records."""
    # Mock data - replace with actual database queries
    return [
        PayrollRecordResponse(
            id=1,
            employee_id=1,
            employee_name="John Doe",
            pay_period_start="2024-01-01",
            pay_period_end="2024-01-31",
            gross_pay=9500.00,
            net_pay=7125.00,
            federal_tax=1425.00,
            state_tax=475.00,
            social_security=589.00,
            medicare=137.75,
            benefits=348.25,
            overtime_hours=8,
            overtime_pay=950.00,
            deductions=2375.00,
            created_at="2024-02-01T10:00:00Z",
        ),
        PayrollRecordResponse(
            id=2,
            employee_id=2,
            employee_name="Jane Smith",
            pay_period_start="2024-01-01",
            pay_period_end="2024-01-31",
            gross_pay=7500.00,
            net_pay=5625.00,
            federal_tax=1125.00,
            state_tax=375.00,
            social_security=465.00,
            medicare=108.75,
            benefits=300.25,
            overtime_hours=0,
            overtime_pay=0.00,
            deductions=1875.00,
            created_at="2024-02-01T10:00:00Z",
        ),
    ]


@router.get("/{record_id}", response_model=PayrollRecordResponse)
async def get_payroll_record(record_id: int) -> PayrollRecordResponse:
    """Get a specific payroll record by ID."""
    # Mock data - replace with actual database query
    if record_id == 1:
        return PayrollRecordResponse(
            id=1,
            employee_id=1,
            employee_name="John Doe",
            pay_period_start="2024-01-01",
            pay_period_end="2024-01-31",
            gross_pay=9500.00,
            net_pay=7125.00,
            federal_tax=1425.00,
            state_tax=475.00,
            social_security=589.00,
            medicare=137.75,
            benefits=348.25,
            overtime_hours=8,
            overtime_pay=950.00,
            deductions=2375.00,
            created_at="2024-02-01T10:00:00Z",
        )
    raise HTTPException(status_code=404, detail="Payroll record not found")
