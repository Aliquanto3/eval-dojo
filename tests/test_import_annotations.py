"""Import des annotations d'un tableur CSV ou XLSX, ``ed.annotation/1`` (story 8.6, AD-6, AD-9)."""

from __future__ import annotations

import csv
import hashlib
import socket
import sqlite3
from collections.abc import Sequence
from contextlib import closing
from datetime import date, datetime
from pathlib import Path
from typing import Any

import pytest
from openpyxl import Workbook

import evaldojo.cli as cli
from evaldojo.ports.annotation_source import ANNOTATION_COLUMNS
from tests.bench_fixture import CAMPAIGN, KEYS, write_judge
from tests.calibration_fixture import label_line, rows, run_import, write_labels

HEADER = list(ANNOTATION_COLUMNS)
ANNOTATIONS = (
    "SELECT item_key, annotator_id, value, critique, rubric_version, annotated_at, blind "
    "FROM annotation ORDER BY item_key, annotator_id"
)
BATCH = (
    "SELECT status, dataset_id, relative_path, file_sha256, accepted, refused, campaign_id, "
    "bench_commit FROM import_batch WHERE kind = 'annotation' ORDER BY created_at"
)


def row(item: str = KEYS[0], annotator: str = "bruno", label: Any = "true", **changes: Any) -> list:
    values = {
        "item_id": item,
        "annotator_id": annotator,
        "label": label,
        "critique": "Réponse complète",
        "rubric_version": "g1",
        "annotated_at": "2026-12-20T10:30:00Z",
        "blind": "true",
    }
    values.update(changes)
    return [values[name] for name in HEADER]


def write_csv(
    path: Path, lines: Sequence[Sequence[Any]], header: Sequence[str] = HEADER, **options: Any
) -> Path:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle, **options)
        writer.writerow(header)
        writer.writerows(lines)
    return path


def write_xlsx(path: Path, lines: Sequence[Sequence[Any]], header: Sequence[str] = HEADER) -> Path:
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(list(header))
    for line in lines:
        sheet.append(list(line))
    workbook.save(path)
    workbook.close()
    return path


WRITERS = {"csv": write_csv, "xlsx": write_xlsx}


@pytest.fixture
def migrated(data_dir: Path, capsys: pytest.CaptureFixture[str]) -> Path:
    assert cli.main(["migrate"]) == 0
    capsys.readouterr()
    return data_dir / "evaldojo.sqlite3"


@pytest.fixture
def bench(tmp_path: Path, migrated: Path) -> Path:
    """Campagne importée : dataset ``pilot-20261017`` (kind bench), ses trois items, et les
    étiquettes de ``anael`` (KEYS[0] vrai, KEYS[1] faux)."""
    root = tmp_path / "bench"
    write_judge(root, "opus")
    write_labels(root, [label_line(KEYS[0], True, "anael"), label_line(KEYS[1], False, "anael")])
    assert run_import(root) == 0
    return root


def annotate(
    path: Path,
    capsys: pytest.CaptureFixture[str],
    *extra: str,
    dataset: str = CAMPAIGN,
) -> tuple[int, str, str]:
    capsys.readouterr()
    code = cli.main(["import", "annotations", "--dataset", dataset, "--file", str(path), *extra])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


DATA = [
    row(KEYS[0], "bruno", "true"),
    row(KEYS[0], "chloe", "false", critique="", rubric_version="", blind="false"),
    row(KEYS[1], "bruno", "undecidable", annotated_at="2026-12-20", blind=""),
    row(KEYS[2], "bruno", "false", annotated_at="2026-12-20T12:00:00+02:00", blind="1"),
]
EXPECTED = [
    (KEYS[0], "bruno", "true", "Réponse complète", "g1", "2026-12-20T10:30:00.000000Z", 1),
    (KEYS[0], "chloe", "false", None, None, "2026-12-20T10:30:00.000000Z", 0),
    (
        KEYS[1],
        "bruno",
        "undecidable",
        "Réponse complète",
        "g1",
        "2026-12-20T00:00:00.000000Z",
        None,
    ),
    (KEYS[2], "bruno", "false", "Réponse complète", "g1", "2026-12-20T10:00:00.000000Z", 1),
]


@pytest.mark.parametrize("kind", ["csv", "xlsx"])
def test_spreadsheet_forms_one_batch_with_its_rows_and_annotators(
    kind: str, bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = WRITERS[kind](tmp_path / f"notes.{kind}", DATA)
    code, out, _ = annotate(path, capsys)
    assert code == 0, out
    assert out.splitlines()[0] == (
        f"Dataset {CAMPAIGN}, notes.{kind} : importé, 4 acceptée(s), 0 refusée(s)"
    )
    assert rows(migrated, ANNOTATIONS) == EXPECTED
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    assert rows(migrated, BATCH) == [
        ("committed", CAMPAIGN, f"notes.{kind}", sha, 4, 0, None, None)
    ]
    assert rows(migrated, "SELECT id FROM annotator ORDER BY id") == [
        ("anael",),
        ("bruno",),
        ("chloe",),
    ]
    assert rows(
        migrated,
        "SELECT COUNT(*) FROM annotation a JOIN import_batch b ON b.id = a.import_batch_id",
    ) == [(4,)]


def test_xlsx_native_cells_are_converted(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_xlsx(
        tmp_path / "natif.xlsx",
        [
            row(KEYS[0], 7, True, annotated_at=datetime(2026, 12, 20, 10, 30), blind=True),
            row(KEYS[1], 8.0, False, annotated_at=date(2026, 12, 21), blind=0, rubric_version=2),
            row(KEYS[2], "9", "undecidable", annotated_at=None, blind=None, critique=None),
        ],
    )
    code, out, _ = annotate(path, capsys)
    assert code == 0, out
    assert rows(migrated, ANNOTATIONS) == [
        (KEYS[0], "7", "true", "Réponse complète", "g1", "2026-12-20T10:30:00.000000Z", 1),
        (KEYS[1], "8", "false", "Réponse complète", "2", "2026-12-21T00:00:00.000000Z", 0),
        (KEYS[2], "9", "undecidable", None, "g1", None, None),
    ]


def test_csv_semicolon_separator_and_french_spreadsheet_export(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_csv(tmp_path / "fr.csv", DATA, delimiter=";")
    code, out, _ = annotate(path, capsys)
    assert code == 0, out
    assert rows(migrated, ANNOTATIONS) == EXPECTED


@pytest.mark.parametrize("kind", ["csv", "xlsx"])
def test_wrong_headers_refuse_the_whole_file_and_list_the_columns(
    kind: str, bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    header = ["item_id", "annotator", "label", "critique", "rubric_version", "blind", "note"]
    path = WRITERS[kind](tmp_path / f"mauvais.{kind}", [row()], header=header)
    code, out, _ = annotate(path, capsys)
    assert code == 1
    assert "colonnes manquantes : annotator_id, annotated_at" in out
    assert "colonnes en trop : 'annotator', 'note'" in out
    assert rows(migrated, "SELECT COUNT(*) FROM annotation") == [(0,)]
    assert rows(
        migrated, "SELECT status, accepted, refused FROM import_batch WHERE kind = 'annotation'"
    ) == [("failed", 0, 0)]


def test_duplicate_header_is_refused(
    bench: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_csv(tmp_path / "double.csv", [], header=[*HEADER, "label"])
    code, out, _ = annotate(path, capsys)
    assert code == 1
    assert "colonnes en double : label" in out


def test_header_order_is_free(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_csv(
        tmp_path / "ordre.csv", [list(reversed(row(KEYS[0], "bruno", "true")))], header=HEADER[::-1]
    )
    code, out, _ = annotate(path, capsys)
    assert code == 0, out
    assert rows(migrated, ANNOTATIONS) == [EXPECTED[0]]


def test_invalid_rows_are_refused_with_their_reason_and_the_others_go_through(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_csv(
        tmp_path / "mixte.csv",
        [
            row(KEYS[0], "bruno", "true"),  # 2 : valide
            row("", "bruno", "true"),  # 3
            row(KEYS[0], "", "true"),  # 4
            row(KEYS[0], "chloe", "peut-être"),  # 5
            row(f"{CAMPAIGN}|q-999|m1|think_off|c9|r1", "bruno", "true"),  # 6
            row(KEYS[0], "bruno", "false"),  # 7 : doublon de la ligne 2
            row(KEYS[1], "bruno", "true", annotated_at="hier"),  # 8
            row(KEYS[1], "bruno", "true", blind="peut-être"),  # 9
            row(KEYS[1], "br|uno", "true"),  # 10
            row(KEYS[0], "bruno", "false", rubric_version="g2"),  # 11 : autre grille, valide
            row(KEYS[2], "chloe", "", critique=""),  # 12
            [],  # ligne vide ignorée
        ],
    )
    code, out, _ = annotate(path, capsys)
    assert code == 0
    assert "mixte.csv : importé, 2 acceptée(s), 9 refusée(s)" in out
    expected = [
        "ligne 3 : item_id : absent",
        "ligne 4 : annotator_id : absent",
        "ligne 5 : label : 'peut-être' hors de true, false, undecidable",
        "ligne 6 : item absent : aucun item de ce dataset n'a cet item_id",
        "ligne 7 : doublon : même item, même annotateur, même rubric_version",
        "ligne 8 : annotated_at : 'hier' illisible (ISO 8601 attendu)",
        "ligne 9 : blind : 'peut-être' n'est pas un booléen (true, false, 1 ou 0)",
        "ligne 10 : annotator_id ne peut pas contenir « | » : 'br|uno'",
        "ligne 12 : label : absent",
    ]
    for reason in expected:
        assert f"  refus : {reason}" in out
    assert [line[:3] for line in rows(migrated, ANNOTATIONS)] == [
        (KEYS[0], "bruno", "true"),
        (KEYS[0], "bruno", "false"),
    ]
    assert (
        rows(migrated, "SELECT reasons FROM import_batch WHERE kind = 'annotation'")[0][0].count(
            "ligne"
        )
        == 9
    )


def test_annotation_of_another_file_with_the_same_key_is_a_duplicate(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    annotate(write_csv(tmp_path / "a.csv", [row()]), capsys)
    code, out, _ = annotate(write_csv(tmp_path / "b.csv", [row(), row(KEYS[1])]), capsys)
    assert code == 0
    assert "b.csv : importé, 1 acceptée(s), 1 refusée(s)" in out
    assert "  refus : ligne 2 : doublon : même item, même annotateur, même rubric_version" in out


def test_label_author_value_must_match_the_bench_label(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_csv(
        tmp_path / "anael.csv",
        [
            row(KEYS[0], "anael", "true"),  # même valeur que le banc : acceptée
            row(KEYS[1], "anael", "true"),  # le banc dit false : incohérence
            row(KEYS[2], "anael", "true"),  # item sans étiquette de anael : acceptée
            row(KEYS[1], "bruno", "true"),  # autre auteur, autre valeur : acceptée
        ],
    )
    code, out, _ = annotate(path, capsys)
    assert code == 0
    assert "anael.csv : importé, 3 acceptée(s), 1 refusée(s)" in out
    assert (
        "  refus : ligne 3 : incohérence avec le banc : anael a déjà étiqueté cet item false "
        "dans label (bench_commit 213ff2b), pas true" in out
    )
    assert "1 annotation(s) de même valeur que l'étiquette du banc du même auteur" in out
    assert [line[:3] for line in rows(migrated, ANNOTATIONS)] == [
        (KEYS[0], "anael", "true"),
        (KEYS[1], "bruno", "true"),
        (KEYS[2], "anael", "true"),
    ]
    # AD-6 : l'annotation est stockée ; un lecteur réunissant label et annotation compte une fois.
    pairs = rows(
        migrated,
        "SELECT item_key, author FROM label UNION SELECT item_key, annotator_id FROM annotation "
        f"WHERE item_key = '{KEYS[0]}' AND annotator_id = 'anael'",
    )
    assert (KEYS[0], "anael") in pairs
    assert len([p for p in pairs if p == (KEYS[0], "anael")]) == 1


def test_all_rows_invalid_is_a_failed_batch_and_the_fixed_file_imports_without_replace(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_csv(tmp_path / "notes.csv", [row(label="oui")])
    code, out, _ = annotate(path, capsys)
    assert code == 1
    assert "notes.csv : refusé, 0 acceptée(s), 1 refusée(s)" in out
    assert rows(migrated, "SELECT COUNT(*) FROM annotation") == [(0,)]
    write_csv(tmp_path / "notes.csv", [row()])
    code, out, _ = annotate(path, capsys)
    assert code == 0, out
    assert [r[0] for r in rows(migrated, BATCH)] == ["failed", "committed"]


def test_header_only_file_is_a_failed_batch(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out, _ = annotate(write_csv(tmp_path / "vide.csv", []), capsys)
    assert code == 1
    assert "  refus : aucune ligne valide dans le fichier" in out


def test_unknown_dataset_is_a_failed_batch(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_csv(tmp_path / "notes.csv", [row()])
    code, out, _ = annotate(path, capsys, dataset="inconnu")
    assert code == 1
    assert "refus : dataset inconnu : inconnu (importez d'abord ses items, import bench)" in out
    assert rows(
        migrated, "SELECT dataset_id, status FROM import_batch WHERE kind = 'annotation'"
    ) == [("inconnu", "failed")]


def test_dataset_of_another_kind_is_annotated_with_a_warning_nominal_bench_without(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out, _ = annotate(write_csv(tmp_path / "banc.csv", [row()]), capsys)
    assert code == 0
    assert "avertissement" not in out
    with closing(sqlite3.connect(migrated)) as connection, connection:
        connection.execute(
            "INSERT INTO dataset (id, kind, created_at) "
            "VALUES ('paquet', 'pack', '2026-12-20T00:00:00Z')"
        )
        connection.execute(
            "INSERT INTO item (dataset_id, item_key, created_at) "
            "VALUES ('paquet', 'p1', '2026-12-20T00:00:00.000000Z')"
        )
    code, out, _ = annotate(
        write_csv(tmp_path / "paquet.csv", [row("p1")]), capsys, dataset="paquet"
    )
    assert code == 0, out
    assert "  avertissement : le dataset paquet est de kind pack, pas du banc" in out


def test_dataset_option_is_required(bench: Path, tmp_path: Path) -> None:
    path = write_csv(tmp_path / "notes.csv", [row()])
    with pytest.raises(SystemExit) as stop:
        cli.main(["import", "annotations", "--file", str(path)])
    assert stop.value.code == 2


@pytest.mark.parametrize(
    ("name", "content", "reason"),
    [
        ("latin.csv", "item_id;é\n".encode("latin-1"), "le CSV doit être en UTF-8"),
        ("casse.xlsx", b"pas un classeur", "XLSX invalide"),
        ("notes.ods", b"x", "format non pris en charge : .ods"),
        ("vide.csv", b"", "fichier vide : aucune ligne d'en-têtes"),
    ],
)
def test_unreadable_file_is_a_failed_batch(
    name: str,
    content: bytes,
    reason: str,
    bench: Path,
    migrated: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = tmp_path / name
    path.write_bytes(content)
    code, out, _ = annotate(path, capsys)
    assert code == 1
    assert reason in out
    assert rows(migrated, "SELECT status FROM import_batch WHERE kind = 'annotation'") == [
        ("failed",)
    ]


def test_missing_file_is_an_error_without_batch(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, _, err = annotate(tmp_path / "absent.csv", capsys)
    assert code == 1
    assert "Fichier d'annotations introuvable" in err
    assert rows(migrated, "SELECT COUNT(*) FROM import_batch WHERE kind = 'annotation'") == [(0,)]


def test_same_file_is_ignored_modified_file_refused_then_replaced(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_csv(tmp_path / "notes.csv", DATA)
    annotate(path, capsys)
    old_id = rows(migrated, "SELECT id FROM import_batch WHERE kind = 'annotation'")[0][0]
    bench_batches = rows(migrated, "SELECT id FROM import_batch WHERE kind = 'bench' ORDER BY id")

    code, out, _ = annotate(path, capsys)
    assert code == 0
    assert "notes.csv : ignoré (déjà importé pour ce dataset, même sha256)" in out

    write_csv(tmp_path / "notes.csv", [*DATA, row(KEYS[2], "chloe", "true")])
    code, out, _ = annotate(path, capsys)
    assert code == 1
    assert (
        f"notes.csv : refusé (fichier modifié sous le même dataset et le même nom (lot {old_id}) : "
        "relancez avec --replace pour le remplacer)" in out
    )
    assert rows(migrated, "SELECT COUNT(*) FROM annotation") == [(4,)]

    code, out, _ = annotate(path, capsys, "--replace")
    assert code == 0, out
    assert "5 acceptée(s), 0 refusée(s)" in out
    assert f"remplace le lot {old_id}" in out
    assert rows(migrated, "SELECT COUNT(*) FROM annotation") == [(5,)]
    assert rows(
        migrated, "SELECT COUNT(*) FROM import_batch WHERE id = ?".replace("?", f"'{old_id}'")
    ) == [(0,)]
    assert (
        rows(migrated, "SELECT id FROM import_batch WHERE kind = 'bench' ORDER BY id")
        == bench_batches
    )
    assert rows(migrated, "SELECT COUNT(*) FROM verdict") == [(3,)]


def test_same_name_under_another_dataset_is_another_batch(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with closing(sqlite3.connect(migrated)) as connection, connection:
        connection.execute(
            "INSERT INTO dataset (id, kind, created_at) "
            "VALUES ('d2', 'content', '2026-12-20T00:00:00Z')"
        )
        connection.execute(
            "INSERT INTO item (dataset_id, item_key, created_at) "
            "VALUES ('d2', 'x1', '2026-12-20T00:00:00.000000Z')"
        )
    annotate(write_csv(tmp_path / "notes.csv", [row()]), capsys)
    path = write_csv(tmp_path / "notes.csv", [row("x1")])
    code, out, _ = annotate(path, capsys, dataset="d2")
    assert code == 0, out
    assert "importé, 1 acceptée(s)" in out


def test_imports_run_without_provider_keys_and_without_any_network_call(
    tmp_path: Path,
    migrated: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """CAP-11 : ni clé de fournisseur, ni connexion réseau possible."""
    for name in (
        "ANTHROPIC_API_KEY",
        "OPENAI_API_KEY",
        "GEMINI_API_KEY",
        "GOOGLE_API_KEY",
        "MISTRAL_API_KEY",
        "OPENROUTER_API_KEY",
    ):
        monkeypatch.delenv(name, raising=False)

    def refuse(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("appel réseau pendant un import")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    root = tmp_path / "bench"
    write_judge(root, "opus")
    assert run_import(root) == 0
    path = write_xlsx(tmp_path / "notes.xlsx", DATA)
    code, out, _ = annotate(path, capsys)
    assert code == 0, out
    assert rows(migrated, "SELECT COUNT(*) FROM annotation") == [(4,)]


@pytest.mark.parametrize("kind", ["csv", "xlsx"])
def test_headers_are_compared_exactly_without_trimming(
    kind: str, bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    header = [" item_id", *HEADER[1:2], "Label", *HEADER[3:]]
    path = WRITERS[kind](tmp_path / f"espaces.{kind}", [row()], header=header)
    code, out, _ = annotate(path, capsys)
    assert code == 1
    assert "colonnes manquantes : item_id, label" in out
    assert "colonnes en trop : ' item_id', 'Label'" in out
    assert rows(migrated, "SELECT COUNT(*) FROM annotation") == [(0,)]


@pytest.mark.parametrize("kind", ["csv", "xlsx"])
def test_label_must_be_exact_and_identifiers_are_kept_as_they_are(
    kind: str, bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = WRITERS[kind](
        tmp_path / f"exact.{kind}",
        [
            row(KEYS[0], "bruno", "FALSE"),  # 2
            row(KEYS[0], "chloe", "true "),  # 3
            row(f"{KEYS[1]} ", "bruno", "true"),  # 4 : item_id non rogné, inconnu
            row(KEYS[1], "  ", "true"),  # 5 : fait d'espaces, absent
            row(KEYS[2], " bruno", "undecidable"),  # 6 : pseudonyme gardé tel quel
        ],
    )
    code, out, _ = annotate(path, capsys)
    assert code == 0, out
    assert "1 acceptée(s), 4 refusée(s)" in out
    for reason in (
        "ligne 2 : label : 'FALSE' hors de true, false, undecidable",
        "ligne 3 : label : 'true ' hors de true, false, undecidable",
        "ligne 4 : item absent : aucun item de ce dataset n'a cet item_id",
        "ligne 5 : annotator_id : absent",
    ):
        assert f"  refus : {reason}" in out
    assert [line[:3] for line in rows(migrated, ANNOTATIONS)] == [
        (KEYS[2], " bruno", "undecidable")
    ]
    assert (" bruno",) in rows(migrated, "SELECT id FROM annotator")


def test_csv_text_is_kept_while_xlsx_integers_read_as_their_csv_export(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    annotate(write_csv(tmp_path / "a.csv", [row(KEYS[0], "7.0", rubric_version="1.0")]), capsys)
    annotate(write_xlsx(tmp_path / "b.xlsx", [row(KEYS[1], 7.0, rubric_version=1.0)]), capsys)
    stored = rows(migrated, "SELECT item_key, annotator_id, rubric_version FROM annotation")
    assert sorted(stored) == [(KEYS[0], "7.0", "1.0"), (KEYS[1], "7", "1")]


def test_label_changed_between_bench_commits_compares_with_the_last_imported(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # anael : KEYS[1] faux sous 213ff2b, vrai sous le commit importé ensuite.
    write_labels(bench, [label_line(KEYS[0], True, "anael"), label_line(KEYS[1], True, "anael")])
    assert run_import(bench, commit="9e8d7c6") == 0, capsys.readouterr().out
    path = write_csv(
        tmp_path / "anael.csv",
        [row(KEYS[1], "anael", "true"), row(KEYS[1], "anael", "false", rubric_version="g2")],
    )
    code, out, _ = annotate(path, capsys)
    assert code == 0, out
    assert "1 acceptée(s), 1 refusée(s)" in out
    assert (
        "  refus : ligne 3 : incohérence avec le banc : anael a déjà étiqueté cet item true "
        "dans label (bench_commit 9e8d7c6), pas false" in out
    )
    assert (
        "  avertissement : ligne 2 : anael a changé d'étiquette dans label entre bench_commit ; "
        "comparée à celle du dernier importé (9e8d7c6, true)" in out
    )


def test_corrupt_sheet_read_while_iterating_is_a_failed_batch(
    bench: Path, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    import zipfile

    good = write_xlsx(tmp_path / "bon.xlsx", [row()])
    path = tmp_path / "casse.xlsx"
    with zipfile.ZipFile(good) as source, zipfile.ZipFile(path, "w") as target:
        for entry in source.infolist():
            data = source.read(entry)
            if entry.filename == "xl/worksheets/sheet1.xml":
                data = data[: len(data) // 2]
            target.writestr(entry, data)
    code, out, _ = annotate(path, capsys)
    assert code == 1, out
    assert "fichier illisible : XLSX invalide" in out
    assert rows(migrated, "SELECT status FROM import_batch WHERE kind = 'annotation'") == [
        ("failed",)
    ]
