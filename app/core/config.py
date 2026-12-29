"""Configuration management using pydantic-settings."""

import logging
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Server settings
    host: str = "0.0.0.0"
    port: int = 9000
    log_level: str = "INFO"

    # Model settings
    model_path: Path = Path("/app/models")
    default_language: str = "en"
    supported_languages: List[str] = [
        "en", "de", "fr", "es", "ru", "bg", "ja", "zh"
    ]

    # Audio processing
    max_audio_duration: int = 600  # seconds
    sample_rate: int = 16000

    # API settings
    api_title: str = "TinyASR WebService"
    api_version: str = "0.1.0"
    api_description: str = "ASR service using TinyASR models for subtitle generation"

    # Model loading
    model_idle_timeout: int = 300  # seconds (0 = never unload)
    enable_language_detection: bool = True

    # Performance
    max_workers: int = 4

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    @property
    def library_path(self) -> Path:
        """Path to the TinyASR shared library."""
        return Path("/usr/local/lib/libtinyasr.so")

    @property
    def tinylid_model_path(self) -> Path:
        """Path to the TinyLID language detection model."""
        return self.model_path / "tinylid.bin"


# Global settings instance
settings = Settings()


def setup_logging():
    """Configure application logging."""
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
    
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    
    # Set uvicorn logging level
    logging.getLogger("uvicorn").setLevel(log_level)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
