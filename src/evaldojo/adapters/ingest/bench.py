"""Analyseurs des jugements du banc et correspondance d'AD-21, seule et testée (AD-9).

Fichiers lus, et eux seuls (AD-8) : ``campaigns/<campagne>/judgment-<juge>/manifest.json``
(``qb.manifest/1``, phase ``judgment``) et ``judgment.jsonl`` (``qb.judgment/1`` ou
``qb.judgment/2``), sous le dossier ``--data`` (``$QUALITY_BENCH_DATA``). Chaque schéma a
son modèle Pydantic strict et fermé, rangé dans un registre par identifiant ; un schéma
absent du registre refuse le lot, jamais deviné. Les stories suivantes y ajoutent leurs
analyseurs (``qb.label/1``, ``qb.calibration_report``).
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from evaldojo.domain.hashing import canonical_json, sha256_canonical
from evaldojo.domain.measure import InstrumentKey, JudgmentManifest, Verdict
from evaldojo.ports.bench_source import BenchDataError, JudgmentFolderRead, JudgmentFolderRef

CAMPAIGNS_DIR = "campaigns"
JUDGMENT_PREFIX = "judgment-"
MANIFEST_FILE = "manifest.json"
JUDGMENT_FILE = "judgment.jsonl"
INSTRUMENT_PREFIX = "qb:"
# AD-21 : seul « -replay » (rang 1) ou « -replay-N », N entier ≥ 2 écrit sans zéro en tête,
# est un rejeu ; tout autre suffixe (« -replay-start », « -replay-end »…) fait partie du juge.
_REPLAY_RE = re.compile(r"^(?P<base>.+)-replay(?:-(?P<rank>[1-9][0-9]*))?$")

NonEmpty = Annotated[str, Field(min_length=1)]
Count = Annotated[int, Field(ge=0)]


class _Closed(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)


# --- qb.manifest/1 -------------------------------------------------------------------------


class ManifestJudge(_Closed):
    id: NonEmpty
    config_hash: NonEmpty
    endpoint: NonEmpty
    model: NonEmpty
    settings: dict[str, Any]
    prompt_template_hash: NonEmpty
    weights_sha256: NonEmpty | None
    server_version: str | None


class _SetSizes(_Closed):
    think_off: Count
    think_on: Count


class ManifestSet(_Closed):
    id: NonEmpty
    hash: NonEmpty
    n: _SetSizes


class _Generation(_Closed):
    hash: NonEmpty
    resolved: dict[str, Any]


class ManifestBlocking(_Closed):
    set: ManifestSet
    generation: _Generation
    models_resolved: list[dict[str, Any]]
    ollama_version: str | None
    machine: NonEmpty
    harness_hash: NonEmpty
    judge: ManifestJudge | None
    generation_manifest: NonEmpty | None
    backend: Literal["llamacpp"] | None = None
    backend_version: NonEmpty | None = None


class ManifestInformative(_Closed):
    python: NonEmpty
    packages: dict[str, str]
    code_commit: str | None
    nvidia_driver: str | None
    ollama_env: dict[str, str]
    checklist: dict[str, Any]
    prices: dict[str, Any] | None
    relabels: list[dict[str, Any]] | None = None


class ManifestV1(_Closed):
    schema_id: Literal["qb.manifest/1"] = Field(alias="schema")
    phase: Literal["generation", "judgment"]
    campaign: NonEmpty
    created_at: NonEmpty
    blocking: ManifestBlocking
    informative: ManifestInformative


# --- qb.judgment/1 et /2 -------------------------------------------------------------------


class _Tokens(_Closed):
    input: Count
    output: Count


class JudgmentLineV1(_Closed):
    schema_id: Literal["qb.judgment/1"] = Field(alias="schema")
    key: NonEmpty
    generation_key: NonEmpty
    manifest: NonEmpty
    criterion: NonEmpty
    judge: NonEmpty
    # Lu tel quel : la table de correspondance (``VERDICT_VALUES``) décide, ligne refusée
    # avec motif pour une valeur hors table.
    verdict: Any
    probability: Annotated[float, Field(ge=0, le=1)] | None
    tokens: _Tokens
    cost_usd: Annotated[float, Field(ge=0)]
    attempts: Count
    error: str | None
    created_at: NonEmpty


class PromptSent(_Closed):
    system: str
    user: str


class JudgmentLineV2(JudgmentLineV1):
    schema_id: Literal["qb.judgment/2"] = Field(alias="schema")  # type: ignore[assignment]
    rationale: str | None
    prompt: PromptSent | None
    model_version: str | None


type JudgmentLine = JudgmentLineV1 | JudgmentLineV2

# Registres par identifiant de schéma (AD-9) : un schéma absent refuse le lot.
MANIFEST_MODELS: Mapping[str, type[ManifestV1]] = {"qb.manifest/1": ManifestV1}
JUDGMENT_LINE_MODELS: Mapping[str, type[JudgmentLineV1]] = {
    "qb.judgment/1": JudgmentLineV1,
    "qb.judgment/2": JudgmentLineV2,
}


# --- Correspondance d'AD-21 ----------------------------------------------------------------

VERDICT_VALUES: Mapping[bool, str] = {True: "true", False: "false"}


class LineRefusedError(ValueError):
    """Ligne refusée ; le message est son motif."""


def replay_rank(judge_id: str) -> tuple[str, int]:
    """``(juge de base, rang)`` : ``(id, 0)`` hors rejeu, 1 pour ``-replay``, N pour
    ``-replay-N`` (N ≥ 2)."""
    match = _REPLAY_RE.match(judge_id)
    if match is None:
        return judge_id, 0
    rank = match["rank"]
    if rank is None:
        return match["base"], 1
    if int(rank) < 2:
        return judge_id, 0
    return match["base"], int(rank)


def instrument_prompt_hash(judge: ManifestJudge) -> str:
    """``"qb:" + sha256_canonical`` des six champs de ``blocking.judge`` ; ni ``id`` ni
    ``config_hash`` (qui contient l'``id`` et séparerait un juge de son rejeu)."""
    return INSTRUMENT_PREFIX + sha256_canonical(
        {
            "endpoint": judge.endpoint,
            "model": judge.model,
            "settings": judge.settings,
            "weights_sha256": judge.weights_sha256,
            "server_version": judge.server_version,
            "prompt_template_hash": judge.prompt_template_hash,
        }
    )


def rubric_version(blocking_set: ManifestSet) -> str:
    return f"{blocking_set.id}@{blocking_set.hash}"


def manifest_instrument_key(manifest: ManifestV1) -> InstrumentKey:
    """Clé d'instrument que porte chaque verdict du dossier (AD-7, AD-21)."""
    judge = manifest.blocking.judge
    if judge is None:
        raise LineRefusedError("manifeste de jugement sans juge")
    return InstrumentKey(
        judge.model, instrument_prompt_hash(judge), rubric_version(manifest.blocking.set)
    )


def parse_timestamp(text: str, what: str) -> datetime:
    try:
        moment = datetime.fromisoformat(text)
    except ValueError:
        raise LineRefusedError(f"{what} illisible : {text!r}") from None
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise LineRefusedError(f"{what} sans fuseau horaire : {text!r}")
    return moment


def verdict_value(verdict: Any, error: str | None) -> str:
    """``value`` d'une ligne : ``true`` | ``false`` par la table ; ``invalid`` si ``error``."""
    if verdict is not None and not isinstance(verdict, bool):
        raise LineRefusedError(f"verdict hors table : {canonical_json(verdict)}")
    if error is not None:
        return "invalid"
    if verdict is None:
        raise LineRefusedError("verdict nul sans erreur")
    return VERDICT_VALUES[verdict]


def manifest_record(
    manifest: ManifestV1,
    *,
    campaign_id: str,
    bench_commit: str,
    manifest_hash: str,
    import_batch_id: str,
) -> JudgmentManifest:
    """Ligne ``judgment_manifest`` (AD-9) : hashes recopiés, jamais recalculés."""
    judge = manifest.blocking.judge
    if judge is None:
        raise LineRefusedError("manifeste de jugement sans juge")
    return JudgmentManifest(
        campaign_id=campaign_id,
        bench_commit=bench_commit,
        judge_id=judge.id,
        manifest_hash=manifest_hash,
        import_batch_id=import_batch_id,
        config_hash=judge.config_hash,
        prompt_template_hash=judge.prompt_template_hash,
        model=judge.model,
        endpoint=judge.endpoint,
        settings=canonical_json(judge.settings),
        weights_sha256=judge.weights_sha256,
        server_version=judge.server_version,
        set_id=manifest.blocking.set.id,
        set_hash=manifest.blocking.set.hash,
        code_commit=manifest.informative.code_commit,
        created_at=parse_timestamp(manifest.created_at, "created_at du manifeste"),
    )


def verdict_from_line(
    line: JudgmentLine,
    manifest: ManifestV1,
    *,
    campaign_id: str,
    bench_commit: str,
    judgment_manifest_id: str,
    import_batch_id: str,
) -> Verdict:
    """Correspondance d'AD-21 d'une ligne et du ``blocking`` de son manifeste."""
    judge = manifest.blocking.judge
    if judge is None:
        raise LineRefusedError("manifeste de jugement sans juge")
    if line.judge != judge.id:
        raise LineRefusedError(f"juge de la ligne « {line.judge} » différent du manifeste")
    v2 = isinstance(line, JudgmentLineV2)
    prompt = line.prompt if v2 else None
    return Verdict(
        dataset_id=campaign_id,
        item_key=line.key,
        origin="bench_import",
        role="A",
        # Identifiant entier, rang 0 : ``app.ingest`` range un rejeu sous son juge de base
        # (suffixe retiré, rang N) s'il a la clé d'instrument de l'original (AD-21, CAP-10).
        judge_id=judge.id,
        model_id=judge.model,
        model_version=line.model_version if v2 else None,
        provider=judge.endpoint,
        judged_at=parse_timestamp(line.created_at, "created_at"),
        instrument_prompt_hash=instrument_prompt_hash(judge),
        rubric_version=rubric_version(manifest.blocking.set),
        prompt_text=None if prompt is None else canonical_json(prompt.model_dump()),
        output_text=None,
        rationale=line.rationale if v2 else None,
        judgment_type="binary",
        value=verdict_value(line.verdict, line.error),
        raw_value=canonical_json(line.verdict),
        error=line.error,
        campaign_id=campaign_id,
        bench_commit=bench_commit,
        judgment_manifest_id=judgment_manifest_id,
        replay_group=judge.id,
        replay_index=0,
        import_batch_id=import_batch_id,
    )


# --- Lecture des dossiers ------------------------------------------------------------------


def _errors(error: ValidationError) -> str:
    parts = []
    for detail in error.errors(include_url=False):
        where = ".".join(str(part) for part in detail["loc"]) or "objet"
        parts.append(f"{where} : {detail['msg']}")
    return "; ".join(parts)


def folder_sha256(files: Mapping[str, bytes | None]) -> str:
    """Empreinte d'un dossier-lot : sha256 des lignes ``<nom>\\0<sha256 ou absent>\\n``,
    fichiers dans l'ordre donné."""
    digest = hashlib.sha256()
    for name, content in files.items():
        mark = "absent" if content is None else hashlib.sha256(content).hexdigest()
        digest.update(f"{name}\0{mark}\n".encode())
    return digest.hexdigest()


def _unencodable(raw: Any) -> bool:
    """Vrai si une chaîne de ``raw`` ne s'encode pas en UTF-8 (substitut isolé écrit
    ``\\ud800`` dans le JSON) : SQLite la refuserait à l'écriture, hors du lot."""
    try:
        canonical_json(raw).encode("utf-8")
    except UnicodeEncodeError:
        return True
    return False


def _read(path: Path) -> bytes | None:
    return path.read_bytes() if path.is_file() else None


def _check_identifier(value: str, what: str) -> None:
    if not value or value in {".", ".."} or any(char in value for char in "/\\|"):
        raise BenchDataError(f"{what} invalide : {value!r}")


class BenchDirectory:
    """Campagne du banc sous ``<data>/campaigns/<campagne>/`` (``BenchSource``)."""

    def __init__(self, data_dir: Path, campaign_id: str, bench_commit: str) -> None:
        _check_identifier(campaign_id, "identifiant de campagne")
        _check_identifier(bench_commit, "bench_commit")
        self.data_dir = data_dir
        self.campaign_id = campaign_id
        self.bench_commit = bench_commit
        self.campaign_dir = data_dir / CAMPAIGNS_DIR / campaign_id

    def judgment_folders(self) -> list[JudgmentFolderRef]:
        if not self.campaign_dir.is_dir():
            raise BenchDataError(f"Dossier de campagne introuvable : {self.campaign_dir}")
        refs = []
        for path in self.campaign_dir.iterdir():
            if not path.is_dir() or not path.name.startswith(JUDGMENT_PREFIX):
                continue
            judge_id = path.name.removeprefix(JUDGMENT_PREFIX)
            base, rank = replay_rank(judge_id)
            refs.append(
                JudgmentFolderRef(
                    name=path.name,
                    relative_path=path.relative_to(self.data_dir).as_posix(),
                    judge_id=judge_id,
                    replay_of=base if rank else None,
                    replay_index=rank,
                )
            )
        return sorted(refs, key=lambda ref: (ref.replay_of or ref.judge_id, ref.replay_index))

    def read_judgment_folder(
        self, folder: JudgmentFolderRef, *, import_batch_id: str
    ) -> JudgmentFolderRead:
        directory = self.data_dir / folder.relative_path
        files = {
            MANIFEST_FILE: _read(directory / MANIFEST_FILE),
            JUDGMENT_FILE: _read(directory / JUDGMENT_FILE),
        }
        reader = _FolderReader(self, folder, import_batch_id)
        return reader.read(files)


class _FolderReader:
    def __init__(self, source: BenchDirectory, folder: JudgmentFolderRef, batch_id: str) -> None:
        self.source = source
        self.folder = folder
        self.batch_id = batch_id

    def read(self, files: dict[str, bytes | None]) -> JudgmentFolderRead:
        sha = folder_sha256(files)
        lines, failure = self._lines(files[JUDGMENT_FILE])
        base = {"relative_path": self.folder.relative_path, "file_sha256": sha}
        if failure is None:
            manifest, failure = self._manifest(files[MANIFEST_FILE])
        if failure is not None:
            return JudgmentFolderRead(**base, lines=len(lines), failure=failure)
        objects, refusals = self._objects(lines)
        model, manifest_hash, failure = self._uniform(objects)
        if failure is None:
            try:
                record = manifest_record(
                    manifest,
                    campaign_id=self.source.campaign_id,
                    bench_commit=self.source.bench_commit,
                    manifest_hash=manifest_hash,
                    import_batch_id=self.batch_id,
                )
            except LineRefusedError as error:
                failure = str(error)
        if failure is not None:
            return JudgmentFolderRead(**base, lines=len(lines), failure=failure)
        verdicts = []
        seen: dict[str, int] = {}
        for number, raw in objects:
            try:
                line = model.model_validate(raw, strict=True)
            except ValidationError as error:
                refusals.append((number, f"champ invalide : {_errors(error)}"))
                continue
            try:
                verdict = verdict_from_line(
                    line,
                    manifest,
                    campaign_id=self.source.campaign_id,
                    bench_commit=self.source.bench_commit,
                    judgment_manifest_id=record.id,
                    import_batch_id=self.batch_id,
                )
                key = verdict.dedup_key
            except ValueError as error:  # LineRefusedError, ou dedup_key impossible
                refusals.append((number, str(error)))
                continue
            if key in seen:
                refusals.append((number, f"doublon de dedup_key (gardée : ligne {seen[key]})"))
                continue
            seen[key] = number
            verdicts.append(verdict)
        return JudgmentFolderRead(
            **base,
            lines=len(lines),
            manifest=record,
            instrument_key=manifest_instrument_key(manifest),
            verdicts=tuple(verdicts),
            refusals=tuple(f"ligne {n} : {reason}" for n, reason in sorted(refusals)),
        )

    def _lines(self, content: bytes | None) -> tuple[list[tuple[int, str]], str | None]:
        if content is None:
            return [], f"{JUDGMENT_FILE} absent"
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError:
            return [], f"{JUDGMENT_FILE} n'est pas en UTF-8"
        # Fin de ligne JSONL : « \n » (et « \r\n ») seulement. ``str.splitlines`` couperait
        # aussi sur U+2028, U+0085 ou \x1c, que ``json.dumps(ensure_ascii=False)`` n'échappe pas.
        numbered = [
            (n, line.removesuffix("\r"))
            for n, line in enumerate(text.split("\n"), start=1)
            if line.strip()
        ]
        if not numbered:
            return [], f"{JUDGMENT_FILE} ne contient aucune ligne"
        return numbered, None

    def _manifest(self, content: bytes | None) -> tuple[ManifestV1 | None, str | None]:
        if content is None:
            return None, f"{MANIFEST_FILE} absent"
        try:
            raw = json.loads(content.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            return None, f"{MANIFEST_FILE} illisible : {error}"
        if not isinstance(raw, dict):
            return None, f"{MANIFEST_FILE} n'est pas un objet JSON"
        if _unencodable(raw):
            return None, f"{MANIFEST_FILE} : chaîne non encodable en UTF-8 (substitut isolé)"
        schema = raw.get("schema")
        model = MANIFEST_MODELS.get(schema) if isinstance(schema, str) else None
        if model is None:
            return None, f"schéma de manifeste inconnu : {canonical_json(schema)}"
        if raw.get("phase") == "generation":
            return None, "manifeste en phase generation : seule la phase judgment s'importe"
        try:
            manifest = model.model_validate(raw, strict=True)
        except ValidationError as error:
            return None, f"manifeste invalide : {_errors(error)}"
        judge = manifest.blocking.judge
        if judge is None:
            return None, "manifeste de jugement sans juge (blocking.judge nul)"
        if manifest.campaign != self.source.campaign_id:
            return None, (
                f"campagne du manifeste « {manifest.campaign} » différente de la campagne "
                f"demandée « {self.source.campaign_id} »"
            )
        if judge.id != self.folder.judge_id:
            return None, (
                f"juge du manifeste « {judge.id} » différent du nom du dossier "
                f"« {self.folder.name} »"
            )
        return manifest, None

    @staticmethod
    def _objects(
        lines: list[tuple[int, str]],
    ) -> tuple[list[tuple[int, dict[str, Any]]], list[tuple[int, str]]]:
        objects, refusals = [], []
        for number, text in lines:
            try:
                raw = json.loads(text)
            except json.JSONDecodeError as error:
                refusals.append((number, f"JSON illisible : {error.msg}"))
                continue
            if not isinstance(raw, dict):
                refusals.append((number, "pas un objet JSON"))
                continue
            if _unencodable(raw):
                refusals.append((number, "chaîne non encodable en UTF-8 (substitut isolé)"))
                continue
            objects.append((number, raw))
        return objects, refusals

    @staticmethod
    def _uniform(
        objects: list[tuple[int, dict[str, Any]]],
    ) -> tuple[type[JudgmentLineV1], str, str | None]:
        """Schéma et ``manifest`` uniques sur les lignes, sinon le lot est refusé (AD-9)."""
        schemas = {canonical_json(raw["schema"]) for _, raw in objects if "schema" in raw}
        hashes = {canonical_json(raw["manifest"]) for _, raw in objects if "manifest" in raw}
        if len(schemas) > 1:
            return JudgmentLineV1, "", f"lignes de plusieurs schémas : {', '.join(sorted(schemas))}"
        if len(hashes) > 1:
            return JudgmentLineV1, "", f"lignes de plusieurs manifest : {', '.join(sorted(hashes))}"
        if not schemas:
            return JudgmentLineV1, "", "aucune ligne ne porte de schéma"
        if not hashes:
            return JudgmentLineV1, "", "aucune ligne ne porte de manifest"
        schema = json.loads(schemas.pop())
        model = JUDGMENT_LINE_MODELS.get(schema) if isinstance(schema, str) else None
        if model is None:
            return JudgmentLineV1, "", f"schéma de jugement inconnu : {canonical_json(schema)}"
        manifest_hash = json.loads(hashes.pop())
        if not isinstance(manifest_hash, str) or not manifest_hash:
            return model, "", f"manifest illisible : {canonical_json(manifest_hash)}"
        return model, manifest_hash, None
