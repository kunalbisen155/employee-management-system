from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import Employee, Department, EmploymentStatus
from routes.auth_routes import require_login
from template_env import templates

router = APIRouter()

@router.get("/dashboard")
async def dashboard(request: Request, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect

    total_employees = db.query(Employee).count()
    active_employees = db.query(Employee).filter(Employee.status == EmploymentStatus.ACTIVE).count()
    on_leave = db.query(Employee).filter(Employee.status == EmploymentStatus.ON_LEAVE).count()
    terminated = db.query(Employee).filter(Employee.status == EmploymentStatus.TERMINATED).count()
    total_departments = db.query(Department).count()
    total_salary = db.query(func.sum(Employee.salary)).filter(Employee.status == EmploymentStatus.ACTIVE).scalar() or 0
    avg_salary = db.query(func.avg(Employee.salary)).filter(Employee.status == EmploymentStatus.ACTIVE).scalar() or 0

    dept_stats = db.query(
        Department.name,
        func.count(Employee.id).label("count")
    ).outerjoin(Employee).group_by(Department.id).all()

    recent_employees = db.query(Employee).order_by(Employee.created_at.desc()).limit(5).all()

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "total_employees": total_employees,
        "active_employees": active_employees,
        "on_leave": on_leave,
        "terminated": terminated,
        "total_departments": total_departments,
        "total_salary": total_salary,
        "avg_salary": avg_salary,
        "dept_stats": dept_stats,
        "recent_employees": recent_employees
    })

@router.get("/salary")
async def salary_view(request: Request, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect

    employees = db.query(Employee).filter(Employee.status == EmploymentStatus.ACTIVE).order_by(Employee.salary.desc()).all()
    total = db.query(func.sum(Employee.salary)).filter(Employee.status == EmploymentStatus.ACTIVE).scalar() or 0
    highest = db.query(func.max(Employee.salary)).scalar() or 0
    lowest = db.query(func.min(Employee.salary)).filter(Employee.salary > 0).scalar() or 0
    average = db.query(func.avg(Employee.salary)).filter(Employee.status == EmploymentStatus.ACTIVE).scalar() or 0

    dept_salary = db.query(
        Department.name,
        func.sum(Employee.salary).label("total"),
        func.count(Employee.id).label("count")
    ).join(Employee, Employee.department_id == Department.id).filter(
        Employee.status == EmploymentStatus.ACTIVE
    ).group_by(Department.id).all()

    return templates.TemplateResponse("salary.html", {
        "request": request,
        "employees": employees,
        "total_salary": total,
        "highest_salary": highest,
        "lowest_salary": lowest,
        "average_salary": average,
        "dept_salary": dept_salary
    })
