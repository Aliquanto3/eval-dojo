from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import evaldojo.cli as cli
from evaldojo.adapters.db.migrations import schema_status


class FakeUvicorn:
    """Double de la frontière réseau : on garde l'application au lieu d'ouvrir un port."""

    def __init__(self) -> None:
        self.calls: list[tuple[FastAPI, dict[str, object]]] = []

    def run(self, app: FastAPI, **options: object) -> None:
        self.calls.append((app, options))


@pytest.fixture
def fake_uvicorn(monkeypatch: pytest.MonkeyPatch) -> FakeUvicorn:
    fake = FakeUvicorn()
    monkeypatch.setattr(cli.uvicorn, "run", fake.run)
    return fake


def _read_log_lines(data_dir: Path) -> list[dict[str, object]]:
    text = (data_dir / "logs" / "evaldojo.log").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def test_help_lists_the_four_commands(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["--help"])

    assert exit_info.value.code == 0
    out = capsys.readouterr().out
    for command in ("serve", "migrate", "backup", "import"):
        assert f"    {command} " in out


def test_no_command_prints_help(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main([]) == 0
    assert "usage: evaldojo" in capsys.readouterr().out


def test_import_without_source_asks_for_one(
    data_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["import"]) == 1
    assert capsys.readouterr().err.strip() == (
        "Précisez la source de l'import : evaldojo import bench (voir --help)."
    )


def test_migrate_on_empty_dir_creates_wal_database_at_head(
    data_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["migrate"]) == 0

    database = data_dir / "evaldojo.sqlite3"
    assert schema_status(database).at_head
    with closing(sqlite3.connect(database)) as connection:
        assert connection.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
    assert not (data_dir / "backups").exists()
    assert "Base à jour (0002)" in capsys.readouterr().out


def test_migrate_backs_up_an_existing_database_first(
    data_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["migrate"]) == 0
    with closing(sqlite3.connect(data_dir / "evaldojo.sqlite3")) as connection:
        connection.execute("CREATE TABLE marker (value TEXT)")
        connection.execute("INSERT INTO marker VALUES ('avant')")
        connection.commit()
    capsys.readouterr()

    assert cli.main(["migrate"]) == 0

    backups = sorted((data_dir / "backups").glob("evaldojo-*.sqlite3"))
    assert len(backups) == 1
    with closing(sqlite3.connect(backups[0])) as connection:
        assert connection.execute("SELECT value FROM marker").fetchall() == [("avant",)]
    assert "Sauvegarde avant migration" in capsys.readouterr().out


def test_backup_command_writes_a_copy(data_dir: Path, capsys: pytest.CaptureFixture[str]) -> None:
    cli.main(["migrate"])
    capsys.readouterr()

    assert cli.main(["backup"]) == 0

    backups = list((data_dir / "backups").glob("evaldojo-*.sqlite3"))
    assert len(backups) == 1
    assert schema_status(backups[0]).at_head
    assert "Sauvegarde écrite" in capsys.readouterr().out


def test_backup_command_without_database_fails(
    data_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["backup"]) == 1
    assert "Aucune base à sauvegarder" in capsys.readouterr().err
    assert not (data_dir / "evaldojo.sqlite3").exists()


def test_serve_refuses_a_missing_database(
    data_dir: Path, fake_uvicorn: FakeUvicorn, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["serve"]) == 1

    assert capsys.readouterr().err.strip() == (
        "La base n'est pas à jour : lancez « evaldojo migrate »."
    )
    assert fake_uvicorn.calls == []
    assert not (data_dir / "evaldojo.sqlite3").exists()


def test_serve_refuses_a_database_behind_head(
    data_dir: Path, fake_uvicorn: FakeUvicorn, capsys: pytest.CaptureFixture[str]
) -> None:
    cli.main(["migrate"])
    with closing(sqlite3.connect(data_dir / "evaldojo.sqlite3")) as connection:
        connection.execute("DELETE FROM alembic_version")
        connection.commit()
    capsys.readouterr()

    assert cli.main(["serve"]) == 1

    assert "evaldojo migrate" in capsys.readouterr().err
    assert fake_uvicorn.calls == []


def test_serve_starts_health_and_logs_json_without_secrets(
    data_dir: Path, fake_uvicorn: FakeUvicorn, monkeypatch: pytest.MonkeyPatch
) -> None:
    secret = "sk-test-ne-doit-jamais-sortir-0123456789"
    monkeypatch.setenv("ANTHROPIC_API_KEY", secret)
    monkeypatch.setenv("OPENAI_API_KEY", secret)
    cli.main(["migrate"])

    assert cli.main(["serve"]) == 0

    [(app, options)] = fake_uvicorn.calls
    assert options == {"host": "127.0.0.1", "port": 8000, "log_config": None}
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "schema_revision": ["0002"]}

    lines = _read_log_lines(data_dir)
    startup = lines[0]
    assert startup["event"] == "startup"
    assert startup["level"] == "INFO"
    assert startup["schema_revision"] == ["0002"]
    assert startup["available_models"] == []
    assert str(startup["ts"]).endswith("+00:00")
    assert lines[-1]["event"] == "shutdown"
    log_text = (data_dir / "logs" / "evaldojo.log").read_text(encoding="utf-8")
    assert secret not in log_text


def test_health_reports_a_database_that_fell_behind(data_dir: Path, settings) -> None:
    from evaldojo.web.app import create_app

    cli.main(["migrate"])
    with TestClient(create_app(settings)) as client:
        with closing(sqlite3.connect(data_dir / "evaldojo.sqlite3")) as connection:
            connection.execute("DELETE FROM alembic_version")
            connection.commit()
        response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["detail"] == "La base n'est pas à jour : lancez « evaldojo migrate »."


def test_app_startup_also_refuses_a_database_not_at_head(settings) -> None:
    from evaldojo.web.app import DatabaseNotReadyError, create_app

    with pytest.raises(DatabaseNotReadyError), TestClient(create_app(settings)):
        pass


@pytest.mark.parametrize("command", ["migrate", "backup", "serve"])
def test_commands_reject_a_file_that_is_not_sqlite(
    data_dir: Path, fake_uvicorn: FakeUvicorn, capsys: pytest.CaptureFixture[str], command: str
) -> None:
    data_dir.mkdir()
    (data_dir / "evaldojo.sqlite3").write_text("pas une base", encoding="utf-8")

    assert cli.main([command]) == 1

    assert "n'est pas une base SQLite lisible" in capsys.readouterr().err
    assert fake_uvicorn.calls == []


def test_migrate_explains_missing_migrations_dir(
    data_dir: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    import evaldojo.adapters.db.migrations as migrations

    monkeypatch.setattr(migrations, "MIGRATIONS_DIR", tmp_path / "absent")

    assert cli.main(["migrate"]) == 1

    assert "Migrations introuvables" in capsys.readouterr().err
