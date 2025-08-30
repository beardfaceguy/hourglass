"""Employee response schemas for the HR system."""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, validator


class EmployeeBase(BaseModel):
    """Base employee schema with common fields."""

    first_name: str = Field(..., min_length=1, max_length=100, description="Employee's first name")
    last_name: str = Field(..., min_length=1, max_length=100, description="Employee's last name")
    email: EmailStr = Field(..., description="Employee's email address")
    phone: Optional[str] = Field(None, max_length=20, description="Employee's phone number")
    department: str = Field(..., min_length=1, max_length=100, description="Employee's department")
    position: str = Field(..., min_length=1, max_length=100, description="Employee's job position")
    hire_date: date = Field(..., description="Employee's hire date")
    salary: float = Field(..., gt=0, description="Employee's annual salary")
    manager_id: Optional[int] = Field(None, description="ID of the employee's manager")


class EmployeeCreateRequest(EmployeeBase):
    """Schema for employee creation request."""

    @validator('salary')
    def validate_salary(cls, v):
        """Validate salary is reasonable."""
        if v < 20000:  # Minimum wage equivalent
            raise ValueError('Salary must be at least $20,000')
        if v > 1000000:  # Maximum reasonable salary
            raise ValueError('Salary cannot exceed $1,000,000')
        return v


class EmployeeUpdateRequest(BaseModel):
    """Schema for employee update request."""

    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    department: Optional[str] = Field(None, min_length=1, max_length=100)
    position: Optional[str] = Field(None, min_length=1, max_length=100)
    hire_date: Optional[date] = None
    salary: Optional[float] = Field(None, gt=0)
    manager_id: Optional[int] = None
    is_active: Optional[bool] = None


class EmployeeResponse(EmployeeBase):
    """Schema for employee response."""

    id: int
    employee_id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        """Pydantic configuration."""
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            date: lambda v: v.isoformat()
        }

