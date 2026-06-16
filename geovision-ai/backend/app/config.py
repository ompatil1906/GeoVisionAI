from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "GeoVision AI Backend"
    environment: Literal["development", "production", "test"] = "development"
    api_prefix: str = "/api"
    backend_dir: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[1])
    upload_dir: Path | None = None
    output_dir: Path | None = None
    database_url: str = "sqlite:///./geovision.db"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    max_upload_mb: int = 25
    land_cover_weights_path: str | None = None

    @property
    def uploads_path(self) -> Path:
        return self.upload_dir or self.backend_dir / "uploads"

    @property
    def outputs_path(self) -> Path:
        return self.output_dir or self.backend_dir / "outputs"

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()

