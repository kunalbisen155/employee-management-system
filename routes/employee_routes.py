from fastapi import APIRouter, Request, Form, Depends, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
from database import get_db
from models import Employee, Department, EmploymentStatus
from routes.auth_routes import require_login
from template_env import templates
import re

router = APIRouter(prefix="/employees")

def generate_employee_id(db: Session) -> str:
    count = db.query(Employee).count() + 1
    return f"EMP{count:04d}"

def flash(request: Request, message: str, category: str = "success"):
    if "_flash" not in request.session:
        request.session["_flash"] = []
    flashes = request.session.get("_flash", [])
    flashes.append({"category": category, "message": message})
    request.session["_flash"] = flashes

@router.get("")
async def employee_list(
    request: Request,
    search: Optional[str] = Query(None),
    dept: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db)
):
    redirect = require_login(request)
    if redirect:
        return redirect

    query = db.query(Employee)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Employee.first_name.ilike(search_term),
                Employee.last_name.ilike(search_term),
                Employee.email.ilike(search_term),
                Employee.employee_id.ilike(search_term),
                Employee.position.ilike(search_term),
                Employee.phone.ilike(search_term)
            )
        )

    if dept:
        query = query.filter(Employee.department_id == dept)

    if status:
        query = query.filter(Employee.status == status)

    total = query.count()
    per_page = 10
    employees = query.order_by(Employee.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    departments = db.query(Department).all()
    total_pages = (total + per_page - 1) // per_page

    return templates.TemplateResponse("employees/list.html", {
        "request": request,
        "employees": employees,
        "departments": departments,
        "statuses": [s.value for s in EmploymentStatus],
        "search": search or "",
        "selected_dept": dept,
        "selected_status": status or "",
        "page": page,
        "total": total,
        "total_pages": total_pages
    })

@router.get("/add")
async def add_employee_page(request: Request, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect
    departments = db.query(Department).all()
    return templates.TemplateResponse("employees/add.html", {
        "request": request,
        "departments": departments,
        "statuses": [s.value for s in EmploymentStatus],
        "error": request.session.pop("flash_error", None)
    })

@router.post("/add")
async def add_employee_post(
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    address: str = Form(""),
    position: str = Form(...),
    salary: float = Form(...),
    status: str = Form("Active"),
    department_id: Optional[int] = Form(None),
    date_joined: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    redirect = require_login(request)
    if redirect:
        return redirect

    existing_email = db.query(Employee).filter(Employee.email == email).first()
    if existing_email:
        request.session["flash_error"] = "An employee with this email already exists."
        return RedirectResponse(url="/employees/add", status_code=302)

    phone_clean = re.sub(r"[\s\-\(\)\+]", "", phone)
    if not phone_clean.isdigit() or len(phone_clean) < 7 or len(phone_clean) > 15:
        request.session["flash_error"] = "Enter a valid phone number."
        return RedirectResponse(url="/employees/add", status_code=302)

    employee = Employee(
        employee_id=generate_employee_id(db),
        first_name=first_name.strip(),
        last_name=last_name.strip(),
        email=email.strip(),
        phone=phone.strip(),
        address=address.strip(),
        position=position.strip(),
        salary=salary,
        status=status,
        department_id=department_id if department_id else None,
        date_joined=date_joined
    )
    db.add(employee)
    db.commit()

    flashes = request.session.get("_flash", [])
    flashes.append({"category": "success", "message": f"Employee {employee.full_name} added successfully!"})
    request.session["_flash"] = flashes
    return RedirectResponse(url="/employees", status_code=302)

@router.get("/{employee_id}/edit")
async def edit_employee_page(request: Request, employee_id: int, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        return RedirectResponse(url="/employees", status_code=302)
    departments = db.query(Department).all()
    return templates.TemplateResponse("employees/edit.html", {
        "request": request,
        "employee": employee,
        "departments": departments,
        "statuses": [s.value for s in EmploymentStatus],
        "error": request.session.pop("flash_error", None)
    })

@router.post("/{employee_id}/edit")
async def edit_employee_post(
    request: Request,
    employee_id: int,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    address: str = Form(""),
    position: str = Form(...),
    salary: float = Form(...),
    status: str = Form("Active"),
    department_id: Optional[int] = Form(None),
    date_joined: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    redirect = require_login(request)
    if redirect:
        return redirect

    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        return RedirectResponse(url="/employees", status_code=302)

    existing = db.query(Employee).filter(Employee.email == email, Employee.id != employee_id).first()
    if existing:
        request.session["flash_error"] = "Another employee with this email already exists."
        return RedirectResponse(url=f"/employees/{employee_id}/edit", status_code=302)

    phone_clean = re.sub(r"[\s\-\(\)\+]", "", phone)
    if not phone_clean.isdigit() or len(phone_clean) < 7 or len(phone_clean) > 15:
        request.session["flash_error"] = "Enter a valid phone number."
        return RedirectResponse(url=f"/employees/{employee_id}/edit", status_code=302)

    employee.first_name = first_name.strip()
    employee.last_name = last_name.strip()
    employee.email = email.strip()
    employee.phone = phone.strip()
    employee.address = address.strip()
    employee.position = position.strip()
    employee.salary = salary
    employee.status = status
    employee.department_id = department_id if department_id else None
    employee.date_joined = date_joined
    db.commit()

    flashes = request.session.get("_flash", [])
    flashes.append({"category": "success", "message": f"Employee {employee.full_name} updated successfully!"})
    request.session["_flash"] = flashes
    return RedirectResponse(url="/employees", status_code=302)

@router.post("/{employee_id}/delete")
async def delete_employee(request: Request, employee_id: int, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if employee:
        name = employee.full_name
        db.delete(employee)
        db.commit()
        flashes = request.session.get("_flash", [])
        flashes.append({"category": "success", "message": f"Employee {name} deleted successfully."})
        request.session["_flash"] = flashes
    return RedirectResponse(url="/employees", status_code=302)
