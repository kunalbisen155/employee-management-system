from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import Employee, Department, EmploymentStatus
from routes.auth_routes import require_login
from services.ai_service import generate_workforce_insights, suggest_position_description

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/workforce-insights")
async def workforce_insights(request: Request, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    total_employees = db.query(Employee).count()
    active_employees = db.query(Employee).filter(Employee.status == EmploymentStatus.ACTIVE).count()
    on_leave = db.query(Employee).filter(Employee.status == EmploymentStatus.ON_LEAVE).count()
    terminated = db.query(Employee).filter(Employee.status == EmploymentStatus.TERMINATED).count()
    total_departments = db.query(Department).count()
    total_salary = db.query(func.sum(Employee.salary)).filter(
        Employee.status == EmploymentStatus.ACTIVE
    ).scalar() or 0
    avg_salary = db.query(func.avg(Employee.salary)).filter(
        Employee.status == EmploymentStatus.ACTIVE
    ).scalar() or 0

    dept_breakdown = db.query(
        Department.name,
        func.count(Employee.id).label("count"),
    ).outerjoin(Employee).group_by(Department.id).all()

    top_department = max(dept_breakdown, key=lambda x: x[1])[0] if dept_breakdown else None

    stats = {
        "total_employees": total_employees,
        "active_employees": active_employees,
        "on_leave": on_leave,
        "terminated": terminated,
        "total_departments": total_departments,
        "total_salary": float(total_salary),
        "avg_salary": float(avg_salary),
        "top_department": top_department,
        "dept_breakdown": [(n, c) for n, c in dept_breakdown],
    }

    result = await generate_workforce_insights(stats)
    return JSONResponse(result)


@router.post("/suggest-position")
async def position_suggestion(request: Request):
    redirect = require_login(request)
    if redirect:
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    body = await request.json()
    position = body.get("position", "")
    department = body.get("department", "")
    result = await suggest_position_description(position, department)
    return JSONResponse(result)
