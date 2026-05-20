from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from models import EmploymentStatus
import re

class DepartmentCreate(BaseModel):
    name: str
    description: Optional[str] = None

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError("Department name cannot be empty")
        return v.strip()

class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class DepartmentResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]

    class Config:
        from_attributes = True

class EmployeeCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    address: Optional[str] = None
    position: str
    salary: float
    status: EmploymentStatus = EmploymentStatus.ACTIVE
    department_id: Optional[int] = None
    date_joined: Optional[str] = None

    @field_validator("first_name", "last_name", "position")
    @classmethod
    def fields_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError("This field cannot be empty")
        return v.strip()

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v):
        cleaned = re.sub(r"[\s\-\(\)\+]", "", v)
        if not cleaned.isdigit() or len(cleaned) < 7 or len(cleaned) > 15:
            raise ValueError("Enter a valid phone number (7-15 digits)")
        return v

    @field_validator("salary")
    @classmethod
    def salary_must_be_positive(cls, v):
        if v < 0:
            raise ValueError("Salary cannot be negative")
        return v

class EmployeeUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    position: Optional[str] = None
    salary: Optional[float] = None
    status: Optional[EmploymentStatus] = None
    department_id: Optional[int] = None
    date_joined: Optional[str] = None

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v):
        if v is None:
            return v
        cleaned = re.sub(r"[\s\-\(\)\+]", "", v)
        if not cleaned.isdigit() or len(cleaned) < 7 or len(cleaned) > 15:
            raise ValueError("Enter a valid phone number (7-15 digits)")
        return v

class EmployeeResponse(BaseModel):
    id: int
    employee_id: str
    first_name: str
    last_name: str
    email: str
    phone: str
    address: Optional[str]
    position: str
    salary: float
    status: EmploymentStatus
    department_id: Optional[int]
    date_joined: Optional[str]
    department: Optional[DepartmentResponse]

    class Config:
        from_attributes = True

class AdminCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class LoginForm(BaseModel):
    username: str
    password: str
