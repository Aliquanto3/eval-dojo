"""Import des étiquettes ``qb.label/1`` du banc (story 8.4, AD-9, AD-19)."""

from __future__ import annotations

import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path

import pytest

import evaldojo.cli as cli
from evaldojo.adapters.db.engine import create_db_engine
from evaldojo.adapters.db.measure_reader import SqlMeasureReader
from evaldojo.adapters.db.measure_store import SqlMeasureSession
from evaldojo.adapters.ingest.bench import BenchDirectory
from evaldojo.adapters.ingest.calibration import CalibrationFiles
from evaldojo.app.ingest.bench import import_bench_judgments
from evaldojo.app.ingest.calibration import (
    NO_ITEM_REASON,
    import_labels,
    protocol_warnings,
)
from evaldojo.domain.dedup import dedup_key
from tests.bench_fixture import BENCH_COMMIT, CAMPAIGN, KEYS, write_judge
from tests.calibration_fixture import label_line, rows, run_import, write_labels

LABELS_PATH = "calibration/labels.jsonl"
BATCH = "SELECT {} FROM import_batch WHERE relative_path = 'calibration/labels.jsonl'"
OTHER_KEY = "autre-campagne|q-001|m1|think_off|c1|r1"
NO_ITEM_KEY = f"{CAMPAIGN}|q-999|m1|think_off|c1|r1"


@pytest.fixture
def migrated(data_dir: Path, capsys: pytest.CaptureFixture[str]) -> Path:
    assert cli.main(["migrate"]) == 0
    capsys.readouterr()
    return data_dir / "evaldojo.sqlite3"


@pytest.fixture
def bench(tmp_path: Path) -> Path:
    root = tmp_path / "bench"
    write_judge(root, "opus")
    return root


def test_labels_are_imported_after_the_judgments_in_one_batch(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_labels(
        bench,
        [
            label_line(KEYS[0], True, "anael", note="Texte étrange"),
            label_line(KEYS[1], False, "anael"),
            label_line(KEYS[0], "undecidable", "bruno", labeled_at="2026-10-26T08:30:00Z"),
            label_line(OTHER_KEY, True, "anael"),
            label_line(KEYS[2], None, None, labeled_at=None),
            label_line(NO_ITEM_KEY, True, "anael"),
        ],
    )

    assert run_import(bench) == 0
    out = capsys.readouterr().out

    stored = rows(
        migrated,
        "SELECT item_key, author, value, note, dataset_id, bench_commit, dedup_key "
        "FROM label ORDER BY item_key, author",
    )
    assert stored == [
        (
            KEYS[0],
            "anael",
            "true",
            "Texte étrange",
            CAMPAIGN,
            BENCH_COMMIT,
            dedup_key(CAMPAIGN, KEYS[0], "anael", None, BENCH_COMMIT),
        ),
        (
            KEYS[0],
            "bruno",
            "undecidable",
            None,
            CAMPAIGN,
            BENCH_COMMIT,
            dedup_key(CAMPAIGN, KEYS[0], "bruno", None, BENCH_COMMIT),
        ),
        (
            KEYS[1],
            "anael",
            "false",
            None,
            CAMPAIGN,
            BENCH_COMMIT,
            dedup_key(CAMPAIGN, KEYS[1], "anael", None, BENCH_COMMIT),
        ),
    ]
    assert rows(migrated, "SELECT id FROM annotator ORDER BY id") == [("anael",), ("bruno",)]
    # Les items ne naissent que des jugements : ni l'autre campagne ni la clé sans item.
    assert rows(migrated, "SELECT count(*) FROM item") == [(3,)]

    batches = rows(
        migrated,
        "SELECT relative_path, kind, status, campaign_id, bench_commit, file_sha256, "
        "accepted, refused, reasons FROM import_batch ORDER BY created_at, rowid",
    )
    assert [batch[0] for batch in batches] == [f"campaigns/{CAMPAIGN}/judgment-opus", LABELS_PATH]
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    assert batches[1] == (
        LABELS_PATH,
        "bench",
        "committed",
        CAMPAIGN,
        BENCH_COMMIT,
        sha,
        3,
        1,
        f'["ligne 6 : {NO_ITEM_REASON}"]',
    )
    assert (
        f"{LABELS_PATH} : importé, 3 acceptée(s), 1 refusée(s), "
        "1 d'une autre campagne, 1 à étiqueter" in out
    )
    assert f"  refus : ligne 6 : {NO_ITEM_REASON}" in out


def test_label_date_is_stored_as_utc_day_or_timestamp(migrated: Path, bench: Path) -> None:
    write_labels(
        bench,
        [
            label_line(KEYS[0], True, "anael", labeled_at="2026-10-25"),
            label_line(KEYS[1], True, "anael", labeled_at="2026-10-26T08:30:00Z"),
        ],
    )
    assert run_import(bench) == 0
    from evaldojo.adapters.ingest.calibration import parse_labeled_at

    assert parse_labeled_at("2026-10-25") == datetime(2026, 10, 25, tzinfo=UTC)
    assert parse_labeled_at("2026-10-26T08:30:00Z") == datetime(2026, 10, 26, 8, 30, tzinfo=UTC)
    stored = rows(migrated, "SELECT item_key, labeled_at FROM label ORDER BY item_key")
    assert [row[1][:10] for row in stored] == ["2026-10-25", "2026-10-26"]


def test_label_without_item_is_retried_once_the_item_exists(
    migrated: Path, bench: Path, tmp_path: Path
) -> None:
    write_labels(bench, [label_line(KEYS[0], True, "anael")])
    engine = create_db_engine(migrated)
    session = SqlMeasureSession(engine)
    reader = SqlMeasureReader(engine)
    files = CalibrationFiles(bench, CAMPAIGN, BENCH_COMMIT)
    try:
        options = {"campaign_id": CAMPAIGN, "bench_commit": BENCH_COMMIT}
        first = import_labels(files, session, reader, **options)
        import_bench_judgments(
            BenchDirectory(bench, CAMPAIGN, BENCH_COMMIT), session, reader, **options
        )
        second = import_labels(files, session, reader, **options)
    finally:
        engine.dispose()
    assert (first.status, first.accepted, first.refused) == ("committed", 0, 1)
    assert first.reasons == (f"ligne 1 : {NO_ITEM_REASON}",)
    assert (second.status, second.accepted, second.refused) == ("committed", 1, 0)
    assert rows(migrated, "SELECT item_key, author FROM label") == [(KEYS[0], "anael")]


def test_duplicate_author_and_item_keeps_the_first_line(migrated: Path, bench: Path) -> None:
    write_labels(bench, [label_line(KEYS[0], True, "anael"), label_line(KEYS[0], False, "anael")])
    assert run_import(bench) == 0
    assert rows(migrated, "SELECT value FROM label") == [("true",)]
    assert rows(
        migrated,
        BATCH.format("reasons"),
    ) == [('["ligne 2 : doublon de dedup_key (gardée : ligne 1)"]',)]


@pytest.mark.parametrize(
    ("line", "reason"),
    [
        ("{pas du json", "ligne 1 : JSON illisible : "),
        ("[1, 2]", "ligne 1 : pas un objet JSON"),
        (label_line(KEYS[0], "oui"), "ligne 1 : champ invalide : label.bool : "),
        (label_line(KEYS[0], True, None), "ligne 1 : champ invalide : objet : "),
        (
            label_line(KEYS[0], True, "anael", labeled_at=None),
            "ligne 1 : champ invalide : objet : ",
        ),
        (label_line(KEYS[0], True, "anael", labeled_at="2026-02-30"), "ligne 1 : "),
        (label_line(KEYS[0], True, "a|b"), "ligne 1 : author ne peut pas contenir"),
        (label_line(KEYS[0], True, "anael", extra=1), "ligne 1 : champ invalide : extra : "),
        (label_line(KEYS[0], True, "anael", note=3), "ligne 1 : champ invalide : note : "),
    ],
)
def test_invalid_line_is_refused_with_its_reason_and_others_go_on(
    migrated: Path, bench: Path, line: dict | str, reason: str
) -> None:
    write_labels(bench, [line, label_line(KEYS[1], False, "anael")])
    assert run_import(bench) == 0
    assert rows(migrated, "SELECT item_key FROM label") == [(KEYS[1],)]
    ((accepted, refused, reasons),) = rows(
        migrated,
        BATCH.format("accepted, refused, reasons"),
    )
    assert (accepted, refused) == (1, 1)
    assert reason in reasons


def test_other_campaign_line_is_never_refused_even_when_malformed(
    migrated: Path, bench: Path
) -> None:
    write_labels(bench, [label_line(OTHER_KEY, "oui", None), label_line(KEYS[0], True, "anael")])
    assert run_import(bench) == 0
    assert rows(
        migrated,
        BATCH.format("accepted, refused"),
    ) == [(1, 0)]


def test_prefix_of_another_campaign_is_not_this_campaign(migrated: Path, bench: Path) -> None:
    longer = f"{CAMPAIGN}-bis|q-001|m1|think_off|c1|r1"
    write_labels(bench, [label_line(longer, True, "anael")])
    assert run_import(bench) == 0
    assert rows(migrated, "SELECT count(*) FROM label") == [(0,)]
    assert rows(
        migrated,
        BATCH.format("refused"),
    ) == [(0,)]


def test_bom_crlf_and_unicode_line_separators(migrated: Path, bench: Path) -> None:
    """Fin de ligne JSONL : « \\n » seul ; U+2028 dans une note ne coupe pas la ligne."""
    first = json.dumps(label_line(KEYS[0], True, "anaël", note="a\u2028b"), ensure_ascii=False)
    second = json.dumps(label_line(KEYS[1], False, "anaël"), ensure_ascii=False)
    path = bench / "calibration" / "labels.jsonl"
    path.parent.mkdir(parents=True)
    path.write_bytes(("\ufeff" + first + "\r\n" + second + "\r\n").encode("utf-8"))
    assert run_import(bench) == 0
    assert rows(migrated, "SELECT item_key, author, value, note FROM label ORDER BY item_key") == [
        (KEYS[0], "anaël", "true", "a\u2028b"),
        (KEYS[1], "anaël", "false", None),
    ]


@pytest.mark.parametrize(
    ("content", "reason"),
    [
        (b"\xff\xfe\x00", "labels.jsonl n'est pas en UTF-8"),
        (b"\n  \n", "labels.jsonl ne contient aucune ligne"),
    ],
)
def test_unreadable_file_is_one_failed_batch_without_rows(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str], content: bytes, reason: str
) -> None:
    path = bench / "calibration" / "labels.jsonl"
    path.parent.mkdir(parents=True)
    path.write_bytes(content)
    assert run_import(bench) == 1
    assert rows(
        migrated,
        BATCH.format("status, accepted, reasons"),
    ) == [("failed", 0, f'["{reason}"]')]
    assert rows(migrated, "SELECT count(*) FROM label") == [(0,)]
    assert f"{LABELS_PATH} : refusé" in capsys.readouterr().out


@pytest.mark.parametrize("schema", ["qb.label/2", None, 3])
def test_unknown_schema_refuses_the_whole_file(migrated: Path, bench: Path, schema: object) -> None:
    write_labels(
        bench,
        [label_line(KEYS[0], True, "anael"), label_line(KEYS[1], True, "anael", schema=schema)],
    )
    assert run_import(bench) == 1
    ((status, accepted, refused, reasons),) = rows(
        migrated,
        BATCH.format("status, accepted, refused, reasons"),
    )
    assert (status, accepted, refused) == ("failed", 0, 2)
    assert reasons.startswith("[\"schéma d'étiquette inconnu : ")
    assert rows(migrated, "SELECT count(*) FROM label") == [(0,)]


def test_missing_file_is_skipped_without_batch(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run_import(bench) == 0
    assert rows(migrated, "SELECT relative_path FROM import_batch") == [
        (f"campaigns/{CAMPAIGN}/judgment-opus",)
    ]
    assert f"{LABELS_PATH} : sauté" in capsys.readouterr().out


def test_second_run_rereads_the_labels_without_duplicates(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_labels(bench, [label_line(KEYS[0], True, "anael")])
    assert run_import(bench) == 0
    capsys.readouterr()
    assert run_import(bench) == 0
    out = capsys.readouterr().out
    assert (
        f"{LABELS_PATH} : ignoré (aucune nouvelle étiquette), 0 acceptée(s), "
        "0 refusée(s), 1 déjà importée(s)" in out
    )
    assert rows(migrated, "SELECT count(*) FROM label") == [(1,)]
    assert rows(migrated, "SELECT count(*) FROM annotator") == [(1,)]
    assert rows(migrated, BATCH.format("status")) == [("committed",)]


def test_label_whose_item_appears_later_is_written_alone(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Étiquette dont l'item manquait : refusée, puis écrite seule dans un nouveau lot."""
    write_labels(
        bench, [label_line(KEYS[0], True, "anael"), label_line(NO_ITEM_KEY, True, "anael")]
    )
    assert run_import(bench) == 0
    assert rows(migrated, "SELECT count(*) FROM label") == [(1,)]
    # L'item naît d'un autre juge, le fichier d'étiquettes n'a pas changé (même sha256).
    write_judge(bench, "haiku", (*KEYS, NO_ITEM_KEY))
    capsys.readouterr()
    assert run_import(bench) == 0
    out = capsys.readouterr().out
    assert f"{LABELS_PATH} : importé, 1 acceptée(s), 0 refusée(s), 1 déjà importée(s)" in out
    assert rows(migrated, "SELECT item_key FROM label ORDER BY item_key") == [
        (KEYS[0],),
        (NO_ITEM_KEY,),
    ]
    assert rows(migrated, BATCH.format("status, accepted, refused") + " ORDER BY created_at") == [
        ("committed", 1, 1),
        ("committed", 1, 0),
    ]


def test_modified_file_is_refused_then_replaced_with_replace(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_labels(bench, [label_line(KEYS[0], True, "anael")])
    assert run_import(bench) == 0
    ((old_id,),) = rows(migrated, BATCH.format("id"))
    write_labels(bench, [label_line(KEYS[0], False, "anael"), label_line(KEYS[1], True, "bruno")])
    capsys.readouterr()

    assert run_import(bench) == 1
    assert (
        f"{LABELS_PATH} : refusé (données modifiées sous le même bench_commit"
        in capsys.readouterr().out
    )
    assert rows(migrated, "SELECT value FROM label") == [("true",)]

    assert run_import(bench, "--replace") == 0
    assert rows(migrated, "SELECT item_key, author, value FROM label ORDER BY item_key") == [
        (KEYS[0], "anael", "false"),
        (KEYS[1], "bruno", "true"),
    ]
    ((new_id, accepted, warnings),) = rows(migrated, BATCH.format("id, accepted, warnings"))
    assert new_id != old_id and accepted == 2
    assert f"remplace le lot {old_id}" in warnings
    # Les pseudonymes ne sont jamais supprimés avec le lot.
    assert rows(migrated, "SELECT id FROM annotator ORDER BY id") == [("anael",), ("bruno",)]


def test_replace_after_incremental_rereads_replaces_every_batch(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Deux lots committed pour labels.jsonl (item arrivé entre deux relectures), puis un
    fichier modifié avec --replace : les deux lots sont remplacés dans une transaction."""
    v1 = [label_line(KEYS[0], True, "anael"), label_line(NO_ITEM_KEY, False, "anael")]
    write_labels(bench, v1)
    assert run_import(bench) == 0
    write_judge(bench, "haiku", (*KEYS, NO_ITEM_KEY))
    assert run_import(bench) == 0
    old_ids = [row[0] for row in rows(migrated, BATCH.format("id") + " ORDER BY created_at")]
    assert len(old_ids) == 2

    write_labels(bench, [*v1[:1], label_line(NO_ITEM_KEY, True, "anael"), label_line(KEYS[1])])
    capsys.readouterr()
    assert run_import(bench, "--replace") == 0
    out = capsys.readouterr().out
    assert f"{LABELS_PATH} : importé, 3 acceptée(s), 0 refusée(s)" in out
    assert rows(migrated, "SELECT item_key, value FROM label ORDER BY item_key") == sorted(
        [(KEYS[0], "true"), (NO_ITEM_KEY, "true"), (KEYS[1], "true")]
    )
    ((status, warnings),) = rows(migrated, BATCH.format("status, warnings"))
    assert status == "committed"
    assert all(f"remplace le lot {old_id}" in warnings for old_id in old_ids)
    assert "positives : 3 sur 30" in warnings


def test_protocol_totals_count_only_the_imported_commit(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Le même fichier importé sous deux commits : chaque commit compte ses étiquettes."""
    write_labels(bench, [label_line(KEYS[0], True, "anael")])
    assert run_import(bench) == 0
    capsys.readouterr()
    assert run_import(bench, commit="abcdef1") == 0
    out = capsys.readouterr().out
    assert "étiquettes positives : 1 sur 30 requises" in out
    assert "étiquettes positives : 2 sur" not in out
    assert rows(migrated, "SELECT count(*) FROM label") == [(2,)]


def test_failed_label_batch_is_retried(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = bench / "calibration" / "labels.jsonl"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"\xff")
    assert run_import(bench) == 1
    ((failed_id,),) = rows(migrated, BATCH.format("id"))
    write_labels(bench, [label_line(KEYS[0], True, "anael")])
    capsys.readouterr()

    assert cli.main(["import", "--retry", failed_id, "--data", str(bench)]) == 0
    assert f"Reprise du lot {failed_id} ({LABELS_PATH})" in capsys.readouterr().out
    assert rows(migrated, BATCH.format("status") + " ORDER BY created_at") == [
        ("failed",),
        ("committed",),
    ]
    assert rows(migrated, "SELECT count(*) FROM label") == [(1,)]
    assert f"reprise du lot {failed_id}" in rows(migrated, BATCH.format("warnings"))[1][0]


def test_annotator_shared_with_an_earlier_batch_is_kept(migrated: Path, bench: Path) -> None:
    write_labels(bench, [label_line(KEYS[0], True, "anael")])
    assert run_import(bench) == 0
    write_labels(bench, [label_line(KEYS[1], True, "anael")])
    assert run_import(bench, commit="autre-commit") == 0
    assert rows(migrated, "SELECT count(*) FROM label") == [(2,)]
    assert rows(migrated, "SELECT id FROM annotator") == [("anael",)]


# --- Écarts au protocole (sans rien refuser) -----------------------------------------------


@pytest.mark.parametrize(
    ("positives", "negatives", "annotators", "expected"),
    [
        (30, 30, 3, ()),
        (29, 30, 3, ("étiquettes positives : 29 sur 30 requises (protocole)",)),
        (30, 29, 3, ("étiquettes négatives : 29 sur 30 requises (protocole)",)),
        (30, 30, 2, ("annotateurs : 2 sur 3 requis (protocole)",)),
        (
            0,
            0,
            0,
            (
                "étiquettes positives : 0 sur 30 requises (protocole)",
                "étiquettes négatives : 0 sur 30 requises (protocole)",
                "annotateurs : 0 sur 3 requis (protocole)",
            ),
        ),
    ],
)
def test_protocol_warnings_at_the_thresholds(
    positives: int, negatives: int, annotators: int, expected: tuple[str, ...]
) -> None:
    assert protocol_warnings(positives, negatives, annotators) == expected


def test_report_lists_every_protocol_gap_and_refuses_nothing(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_labels(
        bench, [label_line(KEYS[0], True, "anael"), label_line(KEYS[1], "undecidable", "bruno")]
    )
    assert run_import(bench) == 0
    out = capsys.readouterr().out
    # ``undecidable`` n'est ni positive ni négative ; deux annotateurs sur trois.
    for warning in (
        "étiquettes positives : 1 sur 30 requises (protocole)",
        "étiquettes négatives : 0 sur 30 requises (protocole)",
        "annotateurs : 2 sur 3 requis (protocole)",
    ):
        assert f"  avertissement : {warning}" in out
    assert rows(migrated, "SELECT count(*) FROM label") == [(2,)]
    ((warnings,),) = rows(
        migrated,
        BATCH.format("warnings"),
    )
    assert warnings.count("protocole") == 3


def test_protocol_met_gives_no_warning(
    migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "grand"
    keys = tuple(f"{CAMPAIGN}|q-{n:03d}|m1|think_off|c1|r1" for n in range(60))
    write_judge(root, "opus", keys)
    authors = ("a1", "a2", "a3")
    write_labels(
        root,
        [label_line(key, n < 30, authors[n % 3]) for n, key in enumerate(keys)],
    )
    assert run_import(root) == 0
    assert "protocole" not in capsys.readouterr().out
    assert rows(migrated, "SELECT value, count(*) FROM label GROUP BY value ORDER BY value") == [
        ("false", 30),
        ("true", 30),
    ]


# --- Contrat d'AD-19 sur le banc réel -------------------------------------------------------

BENCH_DATA = os.environ.get("QUALITY_BENCH_DATA")
PILOT = "pilot-20261017"


@pytest.mark.skipif(not BENCH_DATA, reason="QUALITY_BENCH_DATA non défini")
def test_every_labelled_key_of_the_pilot_finds_a_judgment_key() -> None:
    assert BENCH_DATA is not None
    data = Path(BENCH_DATA)
    if not (data / "campaigns" / PILOT / "judgment-opus").is_dir():
        pytest.skip(f"campagne {PILOT} absente de {data}")
    files = CalibrationFiles(data, PILOT, "213ff2b")
    labels = files.read_labels(import_batch_id="contrat")
    assert labels.failure is None and labels.refusals == ()
    assert len(labels.labels) > 0
    source = BenchDirectory(data, PILOT, "213ff2b")
    judged: set[str] = set()
    for folder in source.judgment_folders():
        if folder.replay_index == 0:
            read = source.read_judgment_folder(folder, import_batch_id="contrat")
            judged.update(verdict.item_key for verdict in read.verdicts)
    missing = [line.label.item_key for line in labels.labels if line.label.item_key not in judged]
    assert missing == []
