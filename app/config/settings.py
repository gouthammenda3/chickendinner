"""Application settings using Pydantic Settings."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    database_url: str = "sqlite:///./job_assistant.db"

    # Resume storage - defaults to the user's Documents/resumes folder
    resume_storage_dir: str = str(Path.home() / "Documents" / "resumes")

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_format: Literal["json", "console"] = "console"

    # Feature Flags
    enable_semantic_ranking: bool = False
    enable_llm_ranking: bool = False
    enable_cover_letter: bool = False

    # Discovery Settings
    max_concurrent_source_requests: int = 5
    max_concurrent_job_fetches: int = 10
    request_timeout_seconds: int = 30
    max_retries: int = 3

    # Quality Thresholds (for future phases)
    judge_pass_score: int = 90
    judge_critical_requirement_min: int = 22
    judge_relevant_evidence_min: int = 17
    max_revision_iterations: int = 3


@lru_cache
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()

