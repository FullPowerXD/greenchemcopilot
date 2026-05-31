from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    openrouter_api_key: str = ""
    llm_model: str = "deepseek/deepseek-chat"
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    database_url: str = "sqlite:///./greenchen.db"
    chromadb_dir: str = "./chromadb"
    secret_key: str = "change-this-to-a-random-secret-key"
    port: int = 8000
    frontend_url: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
UPLOAD_DIR = Path("uploads")
KNOWLEDGE_DIR = Path("knowledge_docs")
REPORT_DIR = Path("reports")
UPLOAD_DIR.mkdir(exist_ok=True)
KNOWLEDGE_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)
