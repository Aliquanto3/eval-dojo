"""Analyseurs des étiquettes et du rapport de calibration du banc (AD-9, AD-19, AD-20).

Fichiers lus, et eux seuls (AD-8) : ``<data>/calibration/labels.jsonl`` (``qb.label/1``, commun
à toutes les campagnes du banc) et ``<data>/campaigns/<campagne>/calibration-report.json``.
Comme pour les jugements, chaque schéma a son modèle Pydantic strict dans un registre ; un
schéma absent du registre refuse le fichier. Le rapport ne porte pas d'identifiant : il est
reconnu à son nom, ``qb.calibration_report`` désigne son analyseur, dont le modèle ne couvre
que les champs lus (les autres clés sont ignorées, ce fichier seul le permet).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from evaldojo.adapters.ingest.bench import (
    CAMPAIGNS_DIR,
    _check_identifier,
    _errors,
    _read,
    _unencodable,
)
from evaldojo.domain.hashing import canonical_json
from evaldojo.domain.measure import HumanValue, Label
from evaldojo.ports.calibration_source import LabelLine, LabelsRead, ReportRead

CALIBRATION_DIR = "calibration"
LABELS_FILE = "labels.jsonl"
REPORT_FILE = "calibration-report.json"
REPORT_SCHEMA = "qb.calibration_report"
_DAY_OR_TIMESTAMP = r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}Z)?$"
_HUMAN_VALUES: Mapping[bool | str, HumanValue] = {
    True: "true",
    False: "false",
    "undecidable": "undecidable",
}

NonEmpty = Annotated[str, Field(min_length=1)]
Count = Annotated[int, Field(ge=0)]
# ``null`` : mesure indéfinie (ex. aucun négatif étiqueté → TNR et π de Scott nuls dans le rapport
# du pilote) ; pas de borne [0, 1] : π de Scott et écart de biais peuvent être négatifs.
Rate = Annotated[float, Field(allow_inf_nan=False)] | None


class _Closed(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)


class _Reading(BaseModel):
    """Ne déclare que les champs lus ; toute autre clé est ignorée."""

    model_config = ConfigDict(strict=True, extra="ignore", frozen=True)


# --- qb.label/1 ----------------------------------------------------------------------------


class LabelLineV1(_Closed):
    schema_id: Literal["qb.label/1"] = Field(alias="schema")
    key: NonEmpty
    label: bool | Literal["undecidable"] | None
    author: str | None
    labeled_at: Annotated[str, Field(pattern=_DAY_OR_TIMESTAMP)] | None
    note: str | None

    @model_validator(mode="after")
    def _posed_label_has_author_and_date(self) -> LabelLineV1:
        # Une étiquette posée porte son auteur et sa date ; ``label`` nul = à étiqueter.
        if self.label is not None and not self.author:
            raise ValueError("author : requis pour une étiquette posée")
        if self.label is not None and self.labeled_at is None:
            raise ValueError("labeled_at : requis pour une étiquette posée")
        return self


LABEL_LINE_MODELS: Mapping[str, type[LabelLineV1]] = {"qb.label/1": LabelLineV1}


def parse_labeled_at(text: str) -> datetime:
    """Jour (minuit UTC) ou horodatage UTC ; ``ValueError`` si la date n'existe pas."""
    if len(text) == 10:
        return datetime.fromisoformat(text).replace(tzinfo=UTC)
    return datetime.fromisoformat(text)


# --- Analyseur qb.calibration_report -------------------------------------------------------


class ConfusionRead(_Reading):
    tp: Count
    fn: Count
    fp: Count
    tn: Count
    n: Count
    tpr: Rate
    tpr_ci_low: Rate
    tpr_ci_high: Rate
    tnr: Rate
    tnr_ci_low: Rate
    tnr_ci_high: Rate
    scott_pi: Rate


class BiasIntervalRead(_Reading):
    low: Rate
    high: Rate


class QwenBiasRead(_Reading):
    bias: Rate
    diff_ci: BiasIntervalRead  # intervalle hybride de Newcombe de l'écart de biais


class ConfigurationRead(_Reading):
    id: NonEmpty
    kind: NonEmpty
    status: NonEmpty
    classes: ConfusionRead | None = None
    qwen_bias: QwenBiasRead | None = None

    @model_validator(mode="after")
    def _measured_judge_has_its_measures(self) -> ConfigurationRead:
        if self.kind == "judge" and self.status == "present":
            if self.classes is None:
                raise ValueError("classes : absent pour un juge mesuré")
            if self.qwen_bias is None:
                raise ValueError("qwen_bias : absent pour un juge mesuré")
        return self


class LabelsBlockRead(_Reading):
    used: Count
    true: Count
    false: Count
    undecidable: Count
    to_label: Count
    other_campaigns: Count
    authors: Count


class CalibrationReportRead(_Reading):
    campaign: NonEmpty
    labels: LabelsBlockRead
    configurations: list[ConfigurationRead]


REPORT_MODELS: Mapping[str, type[CalibrationReportRead]] = {REPORT_SCHEMA: CalibrationReportRead}


# --- Lecture -------------------------------------------------------------------------------


def _sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _numbered_lines(text: str) -> list[tuple[int, str]]:
    # JSONL : « \n » (et « \r\n ») seulement, comme pour les jugements (pas ``splitlines``).
    return [
        (n, line.removesuffix("\r"))
        for n, line in enumerate(text.split("\n"), start=1)
        if line.strip()
    ]


class CalibrationFiles:
    """Fichiers de calibration d'une campagne du banc (``CalibrationSource``)."""

    def __init__(self, data_dir: Path, campaign_id: str, bench_commit: str) -> None:
        _check_identifier(campaign_id, "identifiant de campagne")
        _check_identifier(bench_commit, "bench_commit")
        self.data_dir = data_dir
        self.campaign_id = campaign_id
        self.bench_commit = bench_commit
        self.labels_path = data_dir / CALIBRATION_DIR / LABELS_FILE
        self.report_path = data_dir / CAMPAIGNS_DIR / campaign_id / REPORT_FILE

    def _relative(self, path: Path) -> str:
        return path.relative_to(self.data_dir).as_posix()

    # -- labels.jsonl --------------------------------------------------------------------

    def read_labels(self, *, import_batch_id: str) -> LabelsRead:
        relative = self._relative(self.labels_path)
        content = _read(self.labels_path)
        if content is None:
            return LabelsRead(relative_path=relative, absent=True)
        sha = _sha256(content)
        base = {"relative_path": relative, "file_sha256": sha}
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError:
            return LabelsRead(**base, failure=f"{LABELS_FILE} n'est pas en UTF-8")
        lines = _numbered_lines(text)
        if not lines:
            return LabelsRead(**base, failure=f"{LABELS_FILE} ne contient aucune ligne")
        objects, refusals = self._objects(lines)
        failure = self._schema_failure(objects)
        if failure is not None:
            return LabelsRead(**base, lines=len(lines), failure=failure)
        labels: list[LabelLine] = []
        seen: dict[str, int] = {}
        other_campaign = to_label = 0
        prefix = f"{self.campaign_id}|"
        for number, raw in objects:
            key = raw.get("key")
            if isinstance(key, str) and not key.startswith(prefix):
                other_campaign += 1
                continue
            try:
                line = LABEL_LINE_MODELS[raw["schema"]].model_validate(raw, strict=True)
            except ValidationError as error:
                refusals.append((number, f"champ invalide : {_errors(error)}"))
                continue
            if line.label is None:
                to_label += 1
                continue
            try:
                label = self._label(line, import_batch_id)
                dedup = label.dedup_key
            except ValueError as error:
                refusals.append((number, str(error)))
                continue
            if dedup in seen:
                refusals.append((number, f"doublon de dedup_key (gardée : ligne {seen[dedup]})"))
                continue
            seen[dedup] = number
            labels.append(LabelLine(line=number, label=label))
        return LabelsRead(
            **base,
            lines=len(lines),
            labels=tuple(labels),
            refusals=tuple(sorted(refusals)),
            other_campaign=other_campaign,
            to_label=to_label,
        )

    def _label(self, line: LabelLineV1, import_batch_id: str) -> Label:
        assert line.label is not None and line.author is not None  # validé par le modèle
        return Label(
            dataset_id=self.campaign_id,
            item_key=line.key,
            author=line.author,
            value=_HUMAN_VALUES[line.label],
            bench_commit=self.bench_commit,
            import_batch_id=import_batch_id,
            labeled_at=None if line.labeled_at is None else parse_labeled_at(line.labeled_at),
            note=line.note,
        )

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
    def _schema_failure(objects: list[tuple[int, dict[str, Any]]]) -> str | None:
        """Un schéma absent du registre refuse le fichier entier (AD-9)."""
        unknown = {
            canonical_json(raw.get("schema"))
            for _, raw in objects
            if not isinstance(raw.get("schema"), str) or raw["schema"] not in LABEL_LINE_MODELS
        }
        if unknown:
            return f"schéma d'étiquette inconnu : {', '.join(sorted(unknown))}"
        return None

    # -- calibration-report.json ---------------------------------------------------------

    def read_calibration_report(self) -> ReportRead:
        relative = self._relative(self.report_path)
        content = _read(self.report_path)
        if content is None:
            return ReportRead(relative_path=relative, absent=True)
        base = {"relative_path": relative, "file_sha256": _sha256(content)}
        try:
            raw = json.loads(content.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            return ReportRead(**base, failure=f"{REPORT_FILE} illisible : {error}")
        if not isinstance(raw, dict):
            return ReportRead(**base, failure=f"{REPORT_FILE} n'est pas un objet JSON")
        if _unencodable(raw):
            return ReportRead(
                **base, failure=f"{REPORT_FILE} : chaîne non encodable en UTF-8 (substitut isolé)"
            )
        try:
            report = REPORT_MODELS[REPORT_SCHEMA].model_validate(raw, strict=True)
        except ValidationError as error:
            return ReportRead(**base, failure=f"rapport invalide : {_errors(error)}")
        if report.campaign != self.campaign_id:
            return ReportRead(
                **base,
                failure=(
                    f"campagne du rapport « {report.campaign} » différente de la campagne "
                    f"demandée « {self.campaign_id} »"
                ),
            )
        return ReportRead(**base, report=canonical_json(report.model_dump(mode="json")))
