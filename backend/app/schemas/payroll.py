"""Payroll response schemas for the HR system."""

from pydantic import BaseModel


class PayrollRecordResponse(BaseModel):
    """Schema for payroll record response."""

    id: int
    employee_id: int
    pay_period_start: str
    pay_period_end: str
    gross_pay: float
    net_pay: float
    status: str

