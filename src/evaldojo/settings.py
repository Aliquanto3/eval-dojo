"""Configuration unique de l'application (variables préfixées ``EVALDOJO_``)."""

from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

DATABASE_FILENAME = "evaldojo.sqlite3"


class Settings(BaseSettings):
    """Réglages lus dans l'environnement, puis dans ``.env``."""

    model_config = SettingsConfigDict(
        env_prefix="EVALDOJO_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    data_dir: Path = Path("data")
    host: str = "127.0.0.1"
    port: int = 8000

    @property
    def database_path(self) -> Path:
        return self.data_dir / DATABASE_FILENAME

    @property
    def backups_dir(self) -> Path:
        return self.data_dir / "backups"

    @property
    def logs_dir(self) -> Path:
        return self.data_dir / "logs"

    @property
    def database_url(self) -> str:
        return f"sqlite:///{self.database_path.as_posix()}"
