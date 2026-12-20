from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta, timezone

import pytest

from evaldojo.domain.dedup import NULL_MARK, dedup_key
from evaldojo.domain.ids import from_utc_iso, new_id, to_utc_iso
from evaldojo.domain.measure import Annotation, Label, Verdict

# Valeurs calculées à part : sha256 de la chaîne en clair, encodée en UTF-8.
BENCH_KEY = "1e2a451af4ddeaa9565a245687865b1794cef364a848c74f0147a8376ac73272"
REPLAY_2_KEY = "1b27aba2ba7dfa4d79758214f51f83f205c7567af565c69c274c94ef2d9cef6c"
ANNOTATION_KEY = "53fe63aebe8de0d7f56f62af10b4f94e7e5c1860ddf1e571b490698d93c634b9"


def test_dedup_key_matches_reference_values() -> None:
    # "pilot-20261017|pilot-20261017|q12|c3|opus|set-a@abc123|213ff2b|0"
    assert (
        dedup_key("pilot-20261017", "pilot-20261017|q12|c3", "opus", "set-a@abc123", "213ff2b")
        == BENCH_KEY
    )
    assert (
        dedup_key("pilot-20261017", "pilot-20261017|q12|c3", "opus", "set-a@abc123", "213ff2b", 2)
        == REPLAY_2_KEY
    )


def test_missing_rubric_and_source_hash_the_utf8_null_mark() -> None:
    # "pilot-20261017|q7|anael|∅|∅|0" : ∅ (U+2205) encodé en UTF-8 sur trois octets.
    assert NULL_MARK.encode("utf-8") == b"\xe2\x88\x85"
    assert dedup_key("pilot-20261017", "q7", "anael", None, None) == ANNOTATION_KEY


def test_each_component_changes_the_key() -> None:
    base = ("d", "k", "j", "r", "s", 0)
    keys = {
        dedup_key(*base),
        dedup_key("d2", "k", "j", "r", "s", 0),
        dedup_key("d", "k2", "j", "r", "s", 0),
        dedup_key("d", "k", "j2", "r", "s", 0),
        dedup_key("d", "k", "j", None, "s", 0),
        dedup_key("d", "k", "j", "r", None, 0),
        dedup_key("d", "k", "j", "r", "s", 1),
    }
    assert len(keys) == 7
    assert all(len(key) == 64 for key in keys)


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (("d|x", "k", "j", "r", "s"), "dataset_id ne peut pas contenir"),
        (("d", "k", "j|x", "r", "s"), "author ne peut pas contenir"),
        (("d", "k", "j", "r|x", "s"), "rubric_version ne peut pas contenir"),
        (("d", "k", "j", "r", "s|x"), "source ne peut pas contenir"),
        (("", "k", "j", "r", "s"), "dataset_id doit être une chaîne non vide"),
        (("d", "", "j", "r", "s"), "item_key doit être une chaîne non vide"),
        (("d", "k", "", "r", "s"), "author doit être une chaîne non vide"),
        (("d", "k", "j", "", "s"), "rubric_version doit être une chaîne non vide"),
        (("d", "k", "j", "r", "s", -1), "replay_index doit être un entier positif ou nul"),
        (("d", "k", "j", "r", "s", True), "replay_index doit être un entier positif ou nul"),
    ],
)
def test_dedup_key_rejects_ambiguous_components(args: tuple, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        dedup_key(*args)


def test_records_compute_their_key_with_the_single_function() -> None:
    verdict = Verdict(
        dataset_id="pilot-20261017",
        item_key="pilot-20261017|q12|c3",
        origin="bench_import",
        role="A",
        judge_id="opus",
        judgment_type="binary",
        value="true",
        rubric_version="set-a@abc123",
        bench_commit="213ff2b",
        replay_index=2,
    )
    assert verdict.dedup_key == REPLAY_2_KEY
    pack_verdict = Verdict(
        dataset_id="p",
        item_key="k",
        origin="public_pack",
        role="A",
        judge_id="j",
        judgment_type="pairwise",
        value="tie",
        pack_id="mt-bench",
    )
    assert pack_verdict.dedup_key == dedup_key("p", "k", "j", None, "mt-bench", 0)

    label = Label(
        dataset_id="pilot-20261017",
        item_key="q7",
        author="anael",
        value="undecidable",
        bench_commit="213ff2b",
        import_batch_id="b",
    )
    assert label.dedup_key == dedup_key("pilot-20261017", "q7", "anael", None, "213ff2b", 0)

    annotation = Annotation(
        dataset_id="pilot-20261017", item_key="q7", annotator_id="anael", value="true"
    )
    assert annotation.dedup_key == ANNOTATION_KEY


def test_new_id_is_a_uuid7() -> None:
    first, second = new_id(), new_id()
    assert uuid.UUID(first).version == 7
    assert first != second


def test_utc_iso_is_fixed_width_utc() -> None:
    paris = timezone(timedelta(hours=1))
    moment = datetime(2026, 12, 21, 9, 30, 5, 12, tzinfo=paris)

    text = to_utc_iso(moment)

    assert text == "2026-12-21T08:30:05.000012Z"
    assert from_utc_iso(text) == moment
    assert from_utc_iso(text).tzinfo == UTC


def test_naive_dates_are_refused() -> None:
    with pytest.raises(ValueError, match="sans fuseau"):
        to_utc_iso(datetime(2026, 12, 21, 9, 30))
    with pytest.raises(ValueError, match="sans fuseau"):
        from_utc_iso("2026-12-21T09:30:00")
