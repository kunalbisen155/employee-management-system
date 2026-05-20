import os

class Settings:
    APP_NAME: str = "Employee Management System"
    APP_VERSION: str = "1.0.0"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "emp-mgmt-super-secret-key-2024-change-in-production")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./employee_management.db")
    SESSION_MAX_AGE: int = 3600
    ADMIN_USERNAME: str = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "admin123")
    ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "admin@company.com")
    ITEMS_PER_PAGE: int = 10
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

settings = Settings()
