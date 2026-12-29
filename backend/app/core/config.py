from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "NOTICE2ACTION"
    app_env: str = "development"
    secret_key: str = "dev-only-change-me-notice2action"
    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:3000"

    database_url: str = "sqlite:///./notice2action.db"
    upload_dir: str = "./uploads"
    max_file_size_mb: int = 20

    jwt_expire_minutes: int = 10080
    jwt_algorithm: str = "HS256"

    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    ai_timeout_seconds: int = 60

    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_provider: str = "auto"

    ocr_enabled: bool = True
    tesseract_cmd: str = ""

    demo_mode: bool = True
    rate_limit_per_minute: int = 120
    default_timezone: str = "Asia/Yangon"

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024

    @property
    def live_ai_enabled(self) -> bool:
        return bool(self.openai_api_key.strip()) and not self.demo_mode

    @property
    def analysis_mode(self) -> str:
        return "live" if self.live_ai_enabled else "demo"

    @property
    def upload_path(self) -> Path:
        path = Path(self.upload_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path


@lru_cache
def get_settings() -> Settings:
    return Settings()
