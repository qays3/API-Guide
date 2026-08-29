from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APIS_GUIDE_", env_file=".env", extra="ignore")

    project_name: str = "APIs Guide"
    api_prefix: str = "/api/v1"
    version: str = "1.0.0"
    host: str = "127.0.0.1"
    port: int = 8000
    reload: bool = False
    debug: bool = False
    frontend_dir: Path = FRONTEND_DIR
    allowed_hosts: List[str] = Field(default_factory=lambda: ["127.0.0.1", "localhost", "testserver"])
    allowed_origins: List[str] = Field(
        default_factory=lambda: ["http://127.0.0.1:8000", "http://localhost:8000"]
    )
    websocket_origins: List[str] = Field(
        default_factory=lambda: ["ws://127.0.0.1:8000", "ws://localhost:8000"]
    )
    forwarded_allow_ips: str = "127.0.0.1"
    rate_limit_requests: int = 400
    rate_limit_window_seconds: int = 60
    max_query_length: int = 64


@lru_cache
def get_settings() -> Settings:
    return Settings()
