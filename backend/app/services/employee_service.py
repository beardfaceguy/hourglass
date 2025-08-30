"""Employee service layer for business logic and database operations."""

import re
from datetime import date, datetime
from typing import List, Optional
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.schemas.employees import EmployeeCreateRequest, EmployeeUpdateRequest
from app.utils.encryption import encrypt_field


class EmployeeService:
    """Service class for employee operations."""

    def __init__(self, db: Session):
        """Initialize with database session."""
        self.db = db

    def generate_employee_id(self, department: str) -> str:
        """Generate a unique employee ID based on department.
        
        Args:
            department: Employee's department.
            
        Returns:
            Unique employee ID.
        """
        # Get department prefix (first 3 letters, uppercase)
        dept_prefix = department[:3].upper()
        
        # Get count of existing employees in this department
        count = self.db.query(Employee).filter(
            Employee.department == department
        ).count()
        
        # Generate ID: DEP001, DEP002, etc.
        return f"{dept_prefix}{(count + 1):03d}"

    def create_employee(self, employee_data: EmployeeCreateRequest) -> Employee:
        """Create a new employee.
        
        Args:
            employee_data: Employee creation data.
            
        Returns:
            Created employee instance.
            
        Raises:
            ValueError: If email already exists or invalid data.
        """
        # Check if email already exists
        if self.db.query(Employee).filter(Employee.email == employee_data.email).first():
            raise ValueError("Email already exists")
        
        # Generate unique employee ID
        employee_id = self.generate_employee_id(employee_data.department)
        
        # Create employee instance
        employee = Employee(
            employee_id=employee_id,
            first_name=employee_data.first_name,
            last_name=employee_data.last_name,
            email=employee_data.email,
            phone=employee_data.phone,
            department=employee_data.department,
            position=employee_data.position,
            hire_date=employee_data.hire_date,
            salary=employee_data.salary,
            manager_id=employee_data.manager_id,
            employment_status="active",
            is_full_time=True,
            is_active=True
        )
        
        # Encrypt sensitive data
        employee.encrypt_sensitive_data()
        
        # Save to database
        self.db.add(employee)
        self.db.commit()
        self.db.refresh(employee)
        
        # Decrypt for response
        employee.decrypt_sensitive_data()
        
        return employee

    def get_employee(self, employee_id: int) -> Optional[Employee]:
        """Get employee by ID.
        
        Args:
            employee_id: Employee's database ID.
            
        Returns:
            Employee instance or None if not found.
        """
        employee = self.db.query(Employee).filter(Employee.id == employee_id).first()
        if employee:
            employee.decrypt_sensitive_data()
        return employee

    def get_employee_by_employee_id(self, employee_id: str) -> Optional[Employee]:
        """Get employee by employee ID.
        
        Args:
            employee_id: Employee's unique ID (e.g., 'ENG001').
            
        Returns:
            Employee instance or None if not found.
        """
        employee = self.db.query(Employee).filter(Employee.employee_id == employee_id).first()
        if employee:
            employee.decrypt_sensitive_data()
        return employee

    def get_all_employees(self, active_only: bool = True) -> List[Employee]:
        """Get all employees.
        
        Args:
            active_only: If True, only return active employees.
            
        Returns:
            List of employee instances.
        """
        query = self.db.query(Employee)
        if active_only:
            query = query.filter(Employee.is_active == True)
        
        employees = query.all()
        for employee in employees:
            employee.decrypt_sensitive_data()
        
        return employees

    def update_employee(self, employee_id: int, update_data: EmployeeUpdateRequest) -> Optional[Employee]:
        """Update an existing employee.
        
        Args:
            employee_id: Employee's database ID.
            update_data: Update data.
            
        Returns:
            Updated employee instance or None if not found.
            
        Raises:
            ValueError: If email already exists.
        """
        employee = self.get_employee(employee_id)
        if not employee:
            return None
        
        # Check if email is being updated and if it already exists
        if update_data.email and update_data.email != employee.email:
            existing = self.db.query(Employee).filter(
                Employee.email == update_data.email,
                Employee.id != employee_id
            ).first()
            if existing:
                raise ValueError("Email already exists")
        
        # Update fields
        for field, value in update_data.dict(exclude_unset=True).items():
            setattr(employee, field, value)
        
        # Update timestamp
        employee.updated_at = datetime.now()
        
        # Encrypt sensitive data before saving
        employee.encrypt_sensitive_data()
        
        # Save changes
        self.db.commit()
        self.db.refresh(employee)
        
        # Decrypt for response
        employee.decrypt_sensitive_data()
        
        return employee

    def delete_employee(self, employee_id: int) -> bool:
        """Soft delete an employee.
        
        Args:
            employee_id: Employee's database ID.
            
        Returns:
            True if successful, False if employee not found.
        """
        employee = self.get_employee(employee_id)
        if not employee:
            return False
        
        # Soft delete
        employee.is_active = False
        employee.employment_status = "terminated"
        employee.termination_date = date.today()
        employee.updated_at = datetime.now()
        
        self.db.commit()
        return True

    def get_employees_by_department(self, department: str, active_only: bool = True) -> List[Employee]:
        """Get employees by department.
        
        Args:
            department: Department name.
            active_only: If True, only return active employees.
            
        Returns:
            List of employee instances.
        """
        query = self.db.query(Employee).filter(Employee.department == department)
        if active_only:
            query = query.filter(Employee.is_active == True)
        
        employees = query.all()
        for employee in employees:
            employee.decrypt_sensitive_data()
        
        return employees

    def search_employees(self, search_term: str, active_only: bool = True) -> List[Employee]:
        """Search employees by name, email, or employee ID.
        
        Args:
            search_term: Search term.
            active_only: If True, only return active employees.
            
        Returns:
            List of matching employee instances.
        """
        query = self.db.query(Employee)
        
        if active_only:
            query = query.filter(Employee.is_active == True)
        
        # Search in multiple fields
        search_filter = (
            Employee.first_name.ilike(f"%{search_term}%") |
            Employee.last_name.ilike(f"%{search_term}%") |
            Employee.email.ilike(f"%{search_term}%") |
            Employee.employee_id.ilike(f"%{search_term}%") |
            Employee.department.ilike(f"%{search_term}%") |
            Employee.position.ilike(f"%{search_term}%")
        )
        
        employees = query.filter(search_filter).all()
        for employee in employees:
            employee.decrypt_sensitive_data()
        
        return employees



