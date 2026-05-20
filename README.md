# Employee Management System (EMS)

A full-stack **Employee Management System** built with **FastAPI**, **SQLAlchemy**, **SQLite**, and **Jinja2** templates. Includes admin auth, CRUD for employees & departments, salary analytics, and **AI-powered workforce insights**.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green)

## Features

- Admin login with session auth
- Dashboard with workforce metrics
- Employee & department management
- Salary report page
- **AI Workforce Insights** on dashboard (OpenAI optional)
- **AI job description hints** when adding employees

## Quick start (local)

```bash
cd employee_management
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env         # optional: set OPENAI_API_KEY
python main.py
```

Open **http://127.0.0.1:8000** — login: `admin` / `admin123`

## AI setup (optional)

1. Create an API key at [OpenAI](https://platform.openai.com/api-keys)
2. Add to `.env`: `OPENAI_API_KEY=sk-...`
3. Restart the app — dashboard **Generate insights** uses OpenAI; without a key, local summaries still work.

## Upload to GitHub

### 1. Create a GitHub account & repository

1. Go to [github.com](https://github.com) and sign in.
2. Click **+** → **New repository**.
3. Name it e.g. `employee-management-system`.
4. Leave it **Public** (so LinkedIn visitors can view code).
5. Do **not** add README/license on GitHub (you already have one locally).
6. Click **Create repository**.

### 2. Push from VS Code terminal

Open terminal in the folder that contains `main.py`:

```bash
cd C:\Users\ASUS\Downloads\employee_management\employee_management

git init
git add .
git commit -m "Initial commit: Employee Management System with AI insights"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/employee-management-system.git
git push -u origin main
```

Replace `YOUR_USERNAME` and repo name with yours. Use a [Personal Access Token](https://github.com/settings/tokens) as password if Git asks.

### 3. Add topics on GitHub (discoverability)

On your repo page → **⚙ Settings** or edit description → add topics:

`fastapi` `python` `sqlalchemy` `employee-management` `hr-tech` `fullstack` `ai`

## Let anyone try it live (for LinkedIn)

GitHub alone shows **code**. For LinkedIn visitors to **use** the app, deploy free on [Render](https://render.com):

1. Push project to GitHub (steps above).
2. Sign up at Render → **New +** → **Web Service** → connect your repo.
3. Root directory: folder with `main.py` (this repo root if `main.py` is at root).
4. Build: `pip install -r requirements.txt`
5. Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. Add env vars: `SECRET_KEY`, `ADMIN_PASSWORD` (change default!), optional `OPENAI_API_KEY`.
7. Deploy → copy URL e.g. `https://your-app.onrender.com`

Share that **live URL** on LinkedIn so people can open and test without installing anything.

## Project structure

```
├── main.py              # App entry + seed data
├── config.py            # Settings & env vars
├── models.py            # SQLAlchemy models
├── database.py          # DB session
├── template_env.py      # Shared Jinja templates
├── routes/              # API & page routes
├── services/ai_service.py
├── templates/           # HTML (Jinja2)
├── static/              # CSS & JS
└── requirements.txt
```

## LinkedIn post template

Copy and customize:

---

**Built an Employee Management System with Python & AI**

I developed a full-stack HR admin dashboard to manage employees, departments, and payroll in one place.

**Tech stack:** Python · FastAPI · SQLAlchemy · SQLite · Jinja2 · Bootstrap

**What it does:**
- Secure admin login
- Dashboard with live workforce metrics
- CRUD for employees & departments
- Salary analytics
- AI workforce insights & job-description suggestions

**Try it:** [YOUR LIVE DEMO URL]  
**Source code:** [YOUR GITHUB REPO URL]

Open to feedback and collaboration.  
#Python #FastAPI #WebDevelopment #FullStack #AI #OpenSource #LearningInPublic

---

**Tips for reach:** Add 1–2 screenshots or a short screen recording. Pin the post or add the repo under LinkedIn **Featured**.

## License

MIT — free to use and modify for learning and portfolios.
