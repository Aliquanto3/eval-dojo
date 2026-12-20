from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest

from evaldojo.adapters.json_logging import close_logging
from evaldojo.settings import Settings


@pytest.fixture
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """Dossier de données vide ; le dossier courant change pour ne lire aucun ``.env``."""
    directory = tmp_path / "data"
    workdir = tmp_path / "work"
    workdir.mkdir()
    monkeypatch.chdir(workdir)
    monkeypatch.setenv("EVALDOJO_DATA_DIR", str(directory))
    yield directory
    close_logging()


@pytest.fixture
def settings(data_dir: Path) -> Settings:
    return Settings()
