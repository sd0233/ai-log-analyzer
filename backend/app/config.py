"""
Central configuration for the AI Log Analyser backend.
Values are read from environment variables / a .env file at the backend root.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

BACKEND_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_ROOT / ".env")


class Settings:
    # Database
    database_path: str = os.getenv("DATABASE_PATH", "./data/logs.db")
     
    # OpenAI
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # ServiceNow
    servicenow_mode: str = os.getenv("SERVICENOW_MODE", "mock")  # "mock" | "live"
    servicenow_instance_url: str = os.getenv("SERVICENOW_INSTANCE_URL", "")
    servicenow_username: str = os.getenv("SERVICENOW_USERNAME", "")
    servicenow_password: str = os.getenv("SERVICENOW_PASSWORD", "")
    servicenow_table: str = os.getenv("SERVICENOW_TABLE", "incident")
    
    # Access
    app_password: str = os.getenv("APP_PASSWORD", "changeme")
   
    # App
    app_env: str = os.getenv("APP_ENV", "development")
    cors_origins: list[str] = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

    @property
    def database_url(self) -> str:
        db_path = Path(self.database_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{db_path}"


settings = Settings()
