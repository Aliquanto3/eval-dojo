"""Analyseurs du banc et correspondance d'AD-21, colonne par colonne (story 8.3)."""

from __future__ import annotations

import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path

import pytest

from evaldojo.adapters.ingest.bench import (
    BenchDirectory,
    JudgmentLineV1,
    JudgmentLineV2,
    ManifestV1,
    folder_sha256,
    instrument_prompt_hash,
    replay_rank,
    verdict_from_line,
)
from evaldojo.domain.dedup import dedup_key
from evaldojo.domain.hashing import canonical_json, sha256_canonical
from evaldojo.ports.bench_source import BenchDataError, JudgmentFolderRead
from tests.bench_fixture import (
    BENCH_COMMIT,
    CAMPAIGN,
    CONFIG_HASH,
    KEYS,
    MANIFEST_HASH,
    PROMPT_TEMPLATE_HASH,
    SET_HASH,
    line_v1,
    line_v2,
    manifest,
    write_folder,
    write_judge,
)

# Écrit à la main : le texte canonique des six champs de blocking.judge de la fixture.
FIXTURE_INSTRUMENT_TEXT = (
    '{"endpoint":"https://api.anthropic.com/v1/messages/batches","model":"claude-opus-5-5",'
    '"prompt_template_hash":"' + "7" * 64 + '","server_version":null,'
    '"settings":{"effort":"medium","max_attempts":3,"threshold":0.5},"weights_sha256":null}'
)
FIXTURE_INSTRUMENT_HASH = (
    "qb:sha256:" + hashlib.sha256(FIXTURE_INSTRUMENT_TEXT.encode("utf-8")).hexdigest()
)


# --- domain.hashing -------------------------------------------------------------------------


def test_sha256_canonical_matches_a_hand_written_reference() -> None:
    value = {"é": "ü", "b": [True, None], "a": 1}
    assert canonical_json(value) == '{"a":1,"b":[true,null],"é":"ü"}'
    assert sha256_canonical(value) == (
        "sha256:910ccb66e63419e00b056ce385b3c6d97bfd9997000397dfb32913c4615df62a"
    )
    assert value == {"é": "ü", "b": [True, None], "a": 1}  # pure : l'entrée est intacte


def test_sha256_canonical_ignores_key_order_only() -> None:
    assert sha256_canonical({"a": 1, "b": 2}) == sha256_canonical({"b": 2, "a": 1})
    assert sha256_canonical({"a": 1}) != sha256_canonical({"a": 1.0})
    assert sha256_canonical({"a": "1"}) != sha256_canonical({"a": 1})


# --- Rejeux (AD-21) --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("judge_id", "expected"),
    [
        ("opus", ("opus", 0)),
        ("opus-replay", ("opus", 1)),
        ("opus-replay-2", ("opus", 2)),
        ("opus-replay-3", ("opus", 3)),
        ("opus-replay-12", ("opus", 12)),
        ("gemini-decision-replay", ("gemini-decision", 1)),
        ("gemini-decision-replay-start", ("gemini-decision-replay-start", 0)),
        ("gemini-decision-replay-end", ("gemini-decision-replay-end", 0)),
        ("opus-replay-1", ("opus-replay-1", 0)),
        ("opus-replay-0", ("opus-replay-0", 0)),
        ("opus-replay-02", ("opus-replay-02", 0)),
        ("opus-replays", ("opus-replays", 0)),
        ("opus-Replay", ("opus-Replay", 0)),
        ("-replay", ("-replay", 0)),
        ("replay", ("replay", 0)),
    ],
)
def test_only_replay_and_replay_n_suffixes_are_replays(
    judge_id: str, expected: tuple[str, int]
) -> None:
    assert replay_rank(judge_id) == expected


# --- Correspondance d'AD-21 ------------------------------------------------------------------


def _map(line: dict, judge_id: str = "opus"):
    parsed_manifest = ManifestV1.model_validate(manifest(judge_id), strict=True)
    model = JudgmentLineV2 if line["schema"] == "qb.judgment/2" else JudgmentLineV1
    return verdict_from_line(
        model.model_validate(line, strict=True),
        parsed_manifest,
        campaign_id=CAMPAIGN,
        bench_commit=BENCH_COMMIT,
        judgment_manifest_id="manifest-1",
        import_batch_id="batch-1",
    )


def test_v1_line_maps_column_by_column() -> None:
    verdict = _map(line_v1(KEYS[1], verdict=False))

    assert verdict.dataset_id == CAMPAIGN
    assert verdict.item_key == KEYS[1]  # clé brute (AD-19)
    assert verdict.origin == "bench_import"
    assert verdict.role == "A"
    assert verdict.judge_id == "opus"
    assert verdict.model_id == "claude-opus-5-5"
    assert verdict.model_version is None
    assert verdict.provider == "https://api.anthropic.com/v1/messages/batches"
    assert verdict.judged_at == datetime(2026, 10, 18, 10, 0, tzinfo=UTC)
    assert verdict.instrument_prompt_hash == FIXTURE_INSTRUMENT_HASH
    assert verdict.rubric_version == f"pilot-set@{SET_HASH}"
    assert verdict.prompt_text is None
    assert verdict.output_text is None
    assert verdict.rationale is None
    assert verdict.judgment_type == "binary"
    assert verdict.value == "false"
    assert verdict.raw_value == "false"
    assert verdict.error is None
    assert verdict.generator_family is None
    assert verdict.campaign_id == CAMPAIGN
    assert verdict.bench_commit == BENCH_COMMIT
    assert verdict.pack_id is None
    assert verdict.judgment_manifest_id == "manifest-1"
    assert verdict.replay_group == "opus"
    assert verdict.replay_index == 0
    assert verdict.run_id is None
    assert verdict.llm_call_id is None
    assert verdict.import_batch_id == "batch-1"
    assert verdict.dedup_key == dedup_key(
        CAMPAIGN, KEYS[1], "opus", f"pilot-set@{SET_HASH}", BENCH_COMMIT, 0
    )


def test_v2_line_fills_prompt_rationale_and_model_version() -> None:
    verdict = _map(line_v2(), judge_id="opus-rationale")

    assert verdict.judge_id == "opus-rationale"
    assert verdict.replay_group == "opus-rationale"
    assert verdict.model_version == "claude-opus-5-5-20261001"
    assert verdict.rationale == "La réponse cite la bonne source."
    assert verdict.prompt_text == '{"system":"Tu es un juge.","user":"Critère : c1"}'
    assert json.loads(verdict.prompt_text) == {"system": "Tu es un juge.", "user": "Critère : c1"}
    assert verdict.output_text is None
    assert verdict.value == "true"
    assert verdict.raw_value == "true"
    # Même modèle, mêmes réglages, même gabarit que la fixture d'opus : même hash.
    assert verdict.instrument_prompt_hash == FIXTURE_INSTRUMENT_HASH


def test_v2_private_question_leaves_prompt_and_rationale_null() -> None:
    verdict = _map(
        line_v2(prompt=None, rationale=None, model_version=None), judge_id="opus-rationale"
    )
    assert verdict.prompt_text is None
    assert verdict.rationale is None
    assert verdict.model_version is None
    assert verdict.output_text is None


def test_error_line_is_invalid_and_keeps_its_error() -> None:
    verdict = _map(line_v1(verdict=None, error="timeout après 3 tentatives"))
    assert verdict.value == "invalid"
    assert verdict.error == "timeout après 3 tentatives"
    assert verdict.raw_value == "null"


@pytest.mark.parametrize(
    ("changes", "reason"),
    [
        ({"verdict": "yes"}, 'verdict hors table : "yes"'),
        ({"verdict": 1}, "verdict hors table : 1"),
        ({"verdict": None}, "verdict nul sans erreur"),
        ({"judge": "autre"}, "juge de la ligne « autre » différent du manifeste"),
        ({"created_at": "18/10/2026"}, "created_at illisible : '18/10/2026'"),
        ({"created_at": "2026-10-18T10:00:00"}, "created_at sans fuseau horaire"),
    ],
)
def test_out_of_table_values_refuse_the_line(changes: dict, reason: str) -> None:
    with pytest.raises(ValueError, match=reason):
        _map(line_v1(**changes))


def test_instrument_hash_excludes_id_and_config_hash_only() -> None:
    def judge(**changes):
        document = manifest()
        document["blocking"]["judge"].update(changes)
        return ManifestV1.model_validate(document, strict=True).blocking.judge

    base = instrument_prompt_hash(judge())
    assert base == FIXTURE_INSTRUMENT_HASH
    assert instrument_prompt_hash(judge(id="opus-replay", config_hash="d" * 64)) == base
    for field, value in [
        ("endpoint", "https://autre"),
        ("model", "claude-opus-5-6"),
        ("settings", {"effort": "medium", "max_attempts": 4, "threshold": 0.5}),
        ("weights_sha256", "e" * 64),
        ("server_version", "v2"),
        ("prompt_template_hash", "8" * 64),
    ]:
        assert instrument_prompt_hash(judge(**{field: value})) != base, field


# --- Lecture d'un dossier --------------------------------------------------------------------


def _read(root: Path, judge_id: str) -> JudgmentFolderRead:
    source = BenchDirectory(root, CAMPAIGN, BENCH_COMMIT)
    (folder,) = [ref for ref in source.judgment_folders() if ref.judge_id == judge_id]
    return source.read_judgment_folder(folder, import_batch_id="batch-1")


def test_folder_gives_manifest_with_opaque_hashes(tmp_path: Path) -> None:
    write_judge(tmp_path, "opus")
    read = _read(tmp_path, "opus")

    assert read.failure is None
    assert read.relative_path == f"campaigns/{CAMPAIGN}/judgment-opus"
    assert read.lines == 3
    record = read.manifest
    assert record is not None
    assert (record.campaign_id, record.bench_commit, record.judge_id) == (
        CAMPAIGN,
        BENCH_COMMIT,
        "opus",
    )
    assert record.manifest_hash == MANIFEST_HASH
    assert record.config_hash == CONFIG_HASH
    assert record.prompt_template_hash == PROMPT_TEMPLATE_HASH
    assert record.model == "claude-opus-5-5"
    assert record.endpoint == "https://api.anthropic.com/v1/messages/batches"
    assert record.settings == '{"effort":"medium","max_attempts":3,"threshold":0.5}'
    assert record.weights_sha256 is None
    assert record.server_version is None
    assert (record.set_id, record.set_hash) == ("pilot-set", SET_HASH)
    assert record.code_commit == "abc1234"
    assert record.created_at == datetime(2026, 10, 18, 9, 30, tzinfo=UTC)
    assert record.import_batch_id == "batch-1"
    assert [v.item_key for v in read.verdicts] == list(KEYS)
    assert {v.judgment_manifest_id for v in read.verdicts} == {record.id}


def test_folder_sha256_covers_both_files(tmp_path: Path) -> None:
    folder = write_judge(tmp_path, "opus")
    manifest_bytes = (folder / "manifest.json").read_bytes()
    lines_bytes = (folder / "judgment.jsonl").read_bytes()
    expected = hashlib.sha256(
        (
            f"manifest.json\0{hashlib.sha256(manifest_bytes).hexdigest()}\n"
            f"judgment.jsonl\0{hashlib.sha256(lines_bytes).hexdigest()}\n"
        ).encode()
    ).hexdigest()
    assert _read(tmp_path, "opus").file_sha256 == expected
    assert (
        folder_sha256({"manifest.json": None})
        == hashlib.sha256(b"manifest.json\0absent\n").hexdigest()
    )


def test_bad_lines_are_refused_with_their_reason(tmp_path: Path) -> None:
    write_folder(
        tmp_path,
        "opus",
        [
            line_v1(KEYS[0]),
            "{pas du json",
            "[1, 2]",
            line_v1(KEYS[1], verdict="maybe"),
            line_v1(KEYS[0], verdict=False),  # doublon de dedup_key de la ligne 1
            line_v1(KEYS[2], attempts=-1),
            line_v1("cle|vide", extra="x"),
            "",
            line_v1(KEYS[2]),
        ],
    )
    read = _read(tmp_path, "opus")

    assert read.failure is None
    assert read.lines == 8  # la ligne vide n'est pas une ligne
    assert [(v.item_key, v.value) for v in read.verdicts] == [(KEYS[0], "true"), (KEYS[2], "true")]
    assert read.refusals[0].startswith("ligne 2 : JSON illisible")
    assert read.refusals[1] == "ligne 3 : pas un objet JSON"
    assert read.refusals[2] == 'ligne 4 : verdict hors table : "maybe"'
    assert read.refusals[3] == "ligne 5 : doublon de dedup_key (gardée : ligne 1)"
    assert read.refusals[4].startswith("ligne 6 : champ invalide : attempts")
    assert read.refusals[5].startswith("ligne 7 : champ invalide : extra")
    assert len(read.refusals) == 6


def test_crlf_lines_are_read(tmp_path: Path) -> None:
    folder = write_judge(tmp_path, "opus")
    path = folder / "judgment.jsonl"
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    read = _read(tmp_path, "opus")
    assert read.failure is None
    assert len(read.verdicts) == 3


def test_unicode_line_separators_inside_a_string_do_not_split_the_line(tmp_path: Path) -> None:
    """``json.dumps(ensure_ascii=False)`` laisse U+2028, U+0085 et \\x1c bruts dans la ligne."""
    user = "avant\u2028après\u0085fin\x1c."
    write_folder(tmp_path, "opus-rationale", [line_v2(prompt={"system": "s", "user": user})])
    assert "\u2028" in (
        tmp_path / "campaigns" / CAMPAIGN / "judgment-opus-rationale" / "judgment.jsonl"
    ).read_text(encoding="utf-8")
    read = _read(tmp_path, "opus-rationale")
    assert read.refusals == ()
    assert read.lines == 1
    assert read.verdicts[0].prompt_text is not None
    assert json.loads(read.verdicts[0].prompt_text)["user"] == user


def test_lone_surrogate_refuses_the_line_or_the_folder(tmp_path: Path) -> None:
    """Un ``\\ud800`` échappé se lit en JSON mais ne s'écrit pas en UTF-8 (ni dans SQLite)."""
    write_folder(
        tmp_path,
        "opus-rationale",
        [line_v2(KEYS[0]), json.dumps(line_v2(KEYS[1], rationale="\ud800"))],
    )
    read = _read(tmp_path, "opus-rationale")
    assert [v.item_key for v in read.verdicts] == [KEYS[0]]
    assert read.refusals == ("ligne 2 : chaîne non encodable en UTF-8 (substitut isolé)",)

    folder = write_judge(tmp_path, "opus")
    document = manifest("opus")
    document["blocking"]["machine"] = "\ud800"
    (folder / "manifest.json").write_text(json.dumps(document), encoding="utf-8")
    read = _read(tmp_path, "opus")
    assert read.failure == "manifest.json : chaîne non encodable en UTF-8 (substitut isolé)"


def test_utf8_bom_is_accepted(tmp_path: Path) -> None:
    folder = write_judge(tmp_path, "opus")
    for name in ("manifest.json", "judgment.jsonl"):
        path = folder / name
        path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
    read = _read(tmp_path, "opus")
    assert read.failure is None
    assert read.refusals == ()
    assert len(read.verdicts) == 3


def test_separator_in_rubric_becomes_a_line_refusal(tmp_path: Path) -> None:
    document = manifest()
    document["blocking"]["set"]["id"] = "set|bis"
    write_folder(tmp_path, "opus", [line_v1()], document)
    read = _read(tmp_path, "opus")
    assert read.verdicts == ()
    assert read.refusals == (
        "ligne 1 : rubric_version ne peut pas contenir « | » : 'set|bis@" + SET_HASH + "'",
    )


def _generation_manifest() -> dict:
    document = manifest(phase="generation")
    document["blocking"]["judge"] = None
    document["blocking"]["generation_manifest"] = None
    return document


@pytest.mark.parametrize(
    ("document", "lines", "failure"),
    [
        (
            _generation_manifest(),
            [line_v1()],
            "manifeste en phase generation : seule la phase judgment s'importe",
        ),
        (
            manifest(schema="qb.manifest/2"),
            [line_v1()],
            'schéma de manifeste inconnu : "qb.manifest/2"',
        ),
        (
            manifest(campaign="autre-campagne"),
            [line_v1()],
            "campagne du manifeste « autre-campagne » différente de la campagne demandée "
            f"« {CAMPAIGN} »",
        ),
        (
            manifest("opus-bis"),
            [line_v1()],
            "juge du manifeste « opus-bis » différent du nom du dossier « judgment-opus »",
        ),
        (
            None,
            [line_v1(KEYS[0]), line_v1(KEYS[1], manifest="b" * 64)],
            f'lignes de plusieurs manifest : "{"a" * 64}", "{"b" * 64}"',
        ),
        (
            None,
            [line_v1(KEYS[0]), line_v2(KEYS[1], judge_id="opus")],
            'lignes de plusieurs schémas : "qb.judgment/1", "qb.judgment/2"',
        ),
        (None, [line_v1(schema="qb.judgment/9")], 'schéma de jugement inconnu : "qb.judgment/9"'),
        (None, [], "judgment.jsonl ne contient aucune ligne"),
        (manifest(extra=1), [line_v1()], "manifeste invalide : extra"),
    ],
)
def test_whole_folder_is_refused(
    tmp_path: Path, document: dict | None, lines: list, failure: str
) -> None:
    write_folder(tmp_path, "opus", lines, document)
    read = _read(tmp_path, "opus")
    assert read.failure is not None
    assert read.failure.startswith(failure)
    assert read.verdicts == ()
    assert read.manifest is None


def test_missing_files_refuse_the_folder(tmp_path: Path) -> None:
    folder = write_judge(tmp_path, "opus")
    (folder / "manifest.json").unlink()
    assert _read(tmp_path, "opus").failure == "manifest.json absent"
    (folder / "judgment.jsonl").unlink()
    assert _read(tmp_path, "opus").failure == "judgment.jsonl absent"


def test_folders_are_sorted_base_before_replays_by_rank(tmp_path: Path) -> None:
    for judge in (
        "opus-replay-3",
        "zeta",
        "opus-replay",
        "gemini-decision-replay-start",
        "opus",
        "opus-replay-2",
    ):
        write_judge(tmp_path, judge)
    (tmp_path / "campaigns" / CAMPAIGN / "judgment-fichier").write_text("x", encoding="utf-8")
    (tmp_path / "campaigns" / CAMPAIGN / "calibration").mkdir()
    refs = BenchDirectory(tmp_path, CAMPAIGN, BENCH_COMMIT).judgment_folders()
    assert [(ref.name, ref.replay_index, ref.replay_of) for ref in refs] == [
        ("judgment-gemini-decision-replay-start", 0, None),
        ("judgment-opus", 0, None),
        ("judgment-opus-replay", 1, "opus"),
        ("judgment-opus-replay-2", 2, "opus"),
        ("judgment-opus-replay-3", 3, "opus"),
        ("judgment-zeta", 0, None),
    ]


def test_missing_campaign_or_bad_identifiers_raise(tmp_path: Path) -> None:
    with pytest.raises(BenchDataError, match="Dossier de campagne introuvable"):
        BenchDirectory(tmp_path, CAMPAIGN, BENCH_COMMIT).judgment_folders()
    for campaign in ("..", "a/b", "a\\b", "a|b", ""):
        with pytest.raises(BenchDataError, match="identifiant de campagne invalide"):
            BenchDirectory(tmp_path, campaign, BENCH_COMMIT)
    with pytest.raises(BenchDataError, match="bench_commit invalide"):
        BenchDirectory(tmp_path, CAMPAIGN, "a|b")


# --- Contrat d'AD-19 sur le pilote (sauté sans les données du banc) -------------------------

BENCH_DATA = os.environ.get("QUALITY_BENCH_DATA")


@pytest.mark.skipif(not BENCH_DATA, reason="QUALITY_BENCH_DATA non défini (pilot-20261017)")
def test_pilot_opus_and_opus_rationale_judge_the_same_875_keys() -> None:
    assert BENCH_DATA is not None
    source = BenchDirectory(Path(BENCH_DATA), CAMPAIGN, BENCH_COMMIT)
    refs = {ref.judge_id: ref for ref in source.judgment_folders()}
    keys = {}
    for judge in ("opus", "opus-rationale"):
        read = source.read_judgment_folder(refs[judge], import_batch_id="contrat")
        assert read.failure is None, read.failure
        assert read.refusals == ()
        keys[judge] = {verdict.item_key for verdict in read.verdicts}
    assert len(keys["opus"]) == 875
    assert keys["opus"] == keys["opus-rationale"]
