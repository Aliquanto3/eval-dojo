from __future__ import annotations

from pathlib import Path

from evaldojo.settings import Settings


def test_paths_live_under_data_dir(settings: Settings, data_dir: Path) -> None:
    assert settings.data_dir == data_dir
    assert settings.database_path == data_dir / "evaldojo.sqlite3"
    assert settings.backups_dir == data_dir / "backups"
    assert settings.logs_dir == data_dir / "logs"
    assert settings.database_url == f"sqlite:///{(data_dir / 'evaldojo.sqlite3').as_posix()}"


def test_defaults_bind_to_localhost(settings: Settings) -> None:
    assert settings.host == "127.0.0.1"
    assert settings.port == 8000
