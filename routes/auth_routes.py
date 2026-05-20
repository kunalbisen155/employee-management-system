from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from database import get_db
from models import Admin
from template_env import templates

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_current_admin(request: Request):
    return request.session.get("admin_username")

def require_login(request: Request):
    if not request.session.get("admin_username"):
        return RedirectResponse(url="/login", status_code=302)
    return None

@router.get("/login")
async def login_page(request: Request):
    if request.session.get("admin_username"):
        return RedirectResponse(url="/dashboard", status_code=302)
    return templates.TemplateResponse("login.html", {
        "request": request,
        "error": request.session.pop("flash_error", None),
        "success": request.session.pop("flash_success", None)
    })

@router.post("/login")
async def login_post(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    admin = db.query(Admin).filter(Admin.username == username).first()
    if not admin or not pwd_context.verify(password, admin.hashed_password):
        request.session["flash_error"] = "Invalid username or password."
        return RedirectResponse(url="/login", status_code=302)
    request.session["admin_username"] = admin.username
    request.session["admin_email"] = admin.email
    request.session["flash_success"] = f"Welcome back, {admin.username}!"
    return RedirectResponse(url="/dashboard", status_code=302)

@router.get("/logout")
async def logout(request: Request):
    request.session.clear()
    request.session["flash_success"] = "You have been logged out successfully."
    return RedirectResponse(url="/login", status_code=302)
