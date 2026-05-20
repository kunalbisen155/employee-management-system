from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from contextlib import asynccontextmanager
from config import settings
from database import init_db, SessionLocal
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_admin()
    seed_departments()
    seed_sample_employees()
    yield

def seed_admin():
    from models import Admin
    db = SessionLocal()
    try:
        existing = db.query(Admin).filter(Admin.username == settings.ADMIN_USERNAME).first()
        if not existing:
            admin = Admin(
                username=settings.ADMIN_USERNAME,
                email=settings.ADMIN_EMAIL,
                hashed_password=pwd_context.hash(settings.ADMIN_PASSWORD)
            )
            db.add(admin)
            db.commit()
    finally:
        db.close()

def seed_departments():
    from models import Department
    db = SessionLocal()
    try:
        if db.query(Department).count() == 0:
            departments = [
                Department(name="Engineering", description="Software and hardware engineering"),
                Department(name="Human Resources", description="HR and recruitment"),
                Department(name="Finance", description="Accounting and financial planning"),
                Department(name="Marketing", description="Marketing and brand management"),
                Department(name="Operations", description="Business operations and logistics"),
            ]
            db.add_all(departments)
            db.commit()
    finally:
        db.close()

def seed_sample_employees():
    from models import Employee, Department, EmploymentStatus
    db = SessionLocal()
    try:
        if db.query(Employee).count() > 0:
            return
        dept_by_name = {d.name: d.id for d in db.query(Department).all()}
        if not dept_by_name:
            return
        samples = [
            ("EMP0001", "Priya", "Sharma", "priya.sharma@company.com", "9876543210", "Senior Developer", 85000, "Engineering", EmploymentStatus.ACTIVE),
            ("EMP0002", "Rahul", "Verma", "rahul.verma@company.com", "9876543211", "HR Manager", 65000, "Human Resources", EmploymentStatus.ACTIVE),
            ("EMP0003", "Anita", "Patel", "anita.patel@company.com", "9876543212", "Accountant", 55000, "Finance", EmploymentStatus.ACTIVE),
            ("EMP0004", "Vikram", "Singh", "vikram.singh@company.com", "9876543213", "Marketing Lead", 72000, "Marketing", EmploymentStatus.ON_LEAVE),
            ("EMP0005", "Sneha", "Reddy", "sneha.reddy@company.com", "9876543214", "Operations Coordinator", 48000, "Operations", EmploymentStatus.ACTIVE),
            ("EMP0006", "Arjun", "Mehta", "arjun.mehta@company.com", "9876543215", "Junior Developer", 45000, "Engineering", EmploymentStatus.TERMINATED),
        ]
        for emp_id, first, last, email, phone, position, salary, dept_name, status in samples:
            db.add(Employee(
                employee_id=emp_id,
                first_name=first,
                last_name=last,
                email=email,
                phone=phone,
                position=position,
                salary=salary,
                status=status,
                department_id=dept_by_name.get(dept_name),
                date_joined="2024-01-15",
            ))
        db.commit()
    finally:
        db.close()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    max_age=settings.SESSION_MAX_AGE
)

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

from routes.auth_routes import router as auth_router
from routes.employee_routes import router as employee_router
from routes.department_routes import router as department_router
from routes.dashboard_routes import router as dashboard_router
from routes.ai_routes import router as ai_router

app.include_router(auth_router)
app.include_router(employee_router)
app.include_router(department_router)
app.include_router(dashboard_router)
app.include_router(ai_router)

@app.get("/")
async def root():
    return RedirectResponse(url="/dashboard")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
