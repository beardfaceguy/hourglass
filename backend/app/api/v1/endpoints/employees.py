"""Employee management endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.database import get_db
from app.schemas.employees import (
    EmployeeCreateRequest,
    EmployeeResponse,
    EmployeeUpdateRequest,
)
from app.services.employee_service import EmployeeService
from sqlalchemy.orm import Session


router = APIRouter()


@router.get("/", response_model=List[EmployeeResponse])
async def get_employees(
    active_only: bool = Query(True, description="Only return active employees"),
    department: str = Query(None, description="Filter by department"),
    search: str = Query(None, description="Search term for name, email, or employee ID"),
    db: Session = Depends(get_db)
) -> List[EmployeeResponse]:
    """Get all employees with optional filtering."""
    service = EmployeeService(db)
    
    if search:
        employees = service.search_employees(search, active_only)
    elif department:
        employees = service.get_employees_by_department(department, active_only)
    else:
        employees = service.get_all_employees(active_only)
    
    return [EmployeeResponse.from_orm(emp) for emp in employees]


@router.get("/{employee_id}", response_model=EmployeeResponse)
async def get_employee(
    employee_id: int,
    db: Session = Depends(get_db)
) -> EmployeeResponse:
    """Get a specific employee by ID."""
    service = EmployeeService(db)
    employee = service.get_employee(employee_id)
    
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    return EmployeeResponse.from_orm(employee)


@router.post("/", response_model=EmployeeResponse)
async def create_employee(
    employee: EmployeeCreateRequest,
    db: Session = Depends(get_db)
) -> EmployeeResponse:
    """Create a new employee."""
    service = EmployeeService(db)
    
    try:
        created_employee = service.create_employee(employee)
        return EmployeeResponse.from_orm(created_employee)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to create employee")


@router.put("/{employee_id}", response_model=EmployeeResponse)
async def update_employee(
    employee_id: int,
    employee: EmployeeUpdateRequest,
    db: Session = Depends(get_db)
) -> EmployeeResponse:
    """Update an existing employee."""
    service = EmployeeService(db)
    
    try:
        updated_employee = service.update_employee(employee_id, employee)
        if not updated_employee:
            raise HTTPException(status_code=404, detail="Employee not found")
        
        return EmployeeResponse.from_orm(updated_employee)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to update employee")


@router.delete("/{employee_id}")
async def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db)
) -> dict[str, str]:
    """Delete an employee (soft delete)."""
    service = EmployeeService(db)
    
    if service.delete_employee(employee_id):
        return {"message": "Employee deleted successfully"}
    
    raise HTTPException(status_code=404, detail="Employee not found")
