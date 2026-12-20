from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import pytest

from evaldojo.adapters.db.backup import backup_database
from evaldojo.adapters.db.migrations import (
    SchemaStatus,
    schema_status,
    script_heads,
    upgrade_to_head,
)


def _journal_mode(database: Path) -> str:
    with closing(sqlite3.connect(database)) as connection:
        return connection.execute("PRAGMA journal_mode").fetchone()[0]


def test_single_alembic_head() -> None:
    assert script_heads() == ("0001",)


def test_upgrade_from_empty_dir_creates_wal_database_at_head(tmp_path: Path) -> None:
    database = tmp_path / "nested" / "evaldojo.sqlite3"

    status = upgrade_to_head(database)

    assert database.is_file()
    assert status == SchemaStatus(current=("0001",), heads=("0001",))
    assert status.at_head
    assert _journal_mode(database) == "wal"


def test_upgrade_is_idempotent(tmp_path: Path) -> None:
    database = tmp_path / "evaldojo.sqlite3"
    upgrade_to_head(database)

    assert upgrade_to_head(database).current == ("0001",)


def test_schema_status_never_creates_the_database(tmp_path: Path) -> None:
    database = tmp_path / "missing.sqlite3"

    status = schema_status(database)

    assert status == SchemaStatus(current=(), heads=("0001",))
    assert not status.at_head
    assert not database.exists()


def test_schema_status_of_unversioned_database_is_not_at_head(tmp_path: Path) -> None:
    database = tmp_path / "evaldojo.sqlite3"
    with closing(sqlite3.connect(database)) as connection:
        connection.execute("CREATE TABLE something (id INTEGER)")
        connection.commit()

    assert schema_status(database).current == ()
    assert not schema_status(database).at_head


def test_schema_status_of_unknown_revision_is_not_at_head(tmp_path: Path) -> None:
    database = tmp_path / "evaldojo.sqlite3"
    upgrade_to_head(database)
    with closing(sqlite3.connect(database)) as connection:
        connection.execute("UPDATE alembic_version SET version_num = 'old'")
        connection.commit()

    assert schema_status(database).current == ("old",)
    assert not schema_status(database).at_head


def test_at_head_requires_a_known_head() -> None:
    assert not SchemaStatus(current=(), heads=()).at_head
    assert SchemaStatus(current=("a",), heads=("a",)).at_head
    assert not SchemaStatus(current=("a",), heads=("b",)).at_head


def test_backup_copies_uncheckpointed_wal_content(tmp_path: Path) -> None:
    """Une copie de fichier manquerait les pages restées dans le WAL ; l'API de sauvegarde non."""
    database = tmp_path / "evaldojo.sqlite3"
    with closing(sqlite3.connect(database)) as writer:
        writer.execute("PRAGMA journal_mode=WAL")
        writer.execute("PRAGMA wal_autocheckpoint=0")
        writer.execute("CREATE TABLE item (label TEXT)")
        writer.execute("INSERT INTO item VALUES ('dans le WAL')")
        writer.commit()
        assert (tmp_path / "evaldojo.sqlite3-wal").stat().st_size > 0

        copy = backup_database(database, tmp_path / "backups")

    with closing(sqlite3.connect(copy)) as reader:
        assert reader.execute("SELECT label FROM item").fetchall() == [("dans le WAL",)]


def test_backup_name_is_utc_stamped_and_never_overwrites(tmp_path: Path) -> None:
    database = tmp_path / "evaldojo.sqlite3"
    upgrade_to_head(database)
    moment = datetime(2026, 12, 21, 9, 30, 5, 123456, tzinfo=UTC)
    backups = tmp_path / "backups"

    first = backup_database(database, backups, moment=moment)
    second = backup_database(database, backups, moment=moment)
    third = backup_database(database, backups, moment=moment)

    assert first == backups / "evaldojo-20261221T093005123456Z.sqlite3"
    assert second == backups / "evaldojo-20261221T093005123456Z-1.sqlite3"
    assert third == backups / "evaldojo-20261221T093005123456Z-2.sqlite3"
    assert schema_status(third).at_head


def test_backup_of_missing_database_fails_without_creating_it(tmp_path: Path) -> None:
    database = tmp_path / "evaldojo.sqlite3"

    with pytest.raises(FileNotFoundError):
        backup_database(database, tmp_path / "backups")

    assert not database.exists()
    assert not (tmp_path / "backups").exists()
