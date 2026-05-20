from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from database import get_db
from models import Department, Employee
from routes.auth_routes import require_login
from template_env import templates

router = APIRouter(prefix="/departments")

@router.get("")
async def department_list(request: Request, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect
    departments = db.query(Department).all()
    dept_data = []
    for dept in departments:
        count = db.query(Employee).filter(Employee.department_id == dept.id).count()
        dept_data.append({"dept": dept, "employee_count": count})
    return templates.TemplateResponse("departments/list.html", {
        "request": request,
        "dept_data": dept_data,
        "error": request.session.pop("flash_error", None)
    })

@router.post("/add")
async def add_department(
    request: Request,
    name: str = Form(...),
    description: str = Form(""),
    db: Session = Depends(get_db)
):
    redirect = require_login(request)
    if redirect:
        return redirect
    existing = db.query(Department).filter(Department.name == name.strip()).first()
    if existing:
        request.session["flash_error"] = "A department with this name already exists."
        return RedirectResponse(url="/departments", status_code=302)
    dept = Department(name=name.strip(), description=description.strip())
    db.add(dept)
    db.commit()
    flashes = request.session.get("_flash", [])
    flashes.append({"category": "success", "message": f"Department '{name}' added successfully!"})
    request.session["_flash"] = flashes
    return RedirectResponse(url="/departments", status_code=302)

@router.post("/{dept_id}/delete")
async def delete_department(request: Request, dept_id: int, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect
    dept = db.query(Department).filter(Department.id == dept_id).first()
    if dept:
        count = db.query(Employee).filter(Employee.department_id == dept_id).count()
        if count > 0:
            request.session["flash_error"] = f"Cannot delete '{dept.name}' — it has {count} employee(s) assigned."
            return RedirectResponse(url="/departments", status_code=302)
        db.delete(dept)
        db.commit()
        flashes = request.session.get("_flash", [])
        flashes.append({"category": "success", "message": f"Department '{dept.name}' deleted."})
        request.session["_flash"] = flashes
    return RedirectResponse(url="/departments", status_code=302)
