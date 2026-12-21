"""Lecteur d'un tableur d'annotations CSV UTF-8 ou XLSX, au format ``ed.annotation/1`` (AD-9).

Les sept colonnes sont exactes (ordre libre) : les en-têtes sont comparés tels quels, sans
rognage ni changement de casse (seul le BOM UTF-8 d'un CSV est retiré, et les colonnes vides à
droite ignorées) ; un en-tête qui manque, est en trop ou est en double refuse le fichier entier.
Les lignes sont validées une à une ; une ligne invalide est refusée avec son motif, les autres
passent. Les numéros de ligne sont ceux du tableur.

Valeurs : ``label`` vaut exactement ``true``, ``false`` ou ``undecidable`` (ni rognage ni casse ;
un booléen natif XLSX, que le tableur crée quand on tape ``true``, vaut ``true``/``false``) ;
``item_id`` et ``annotator_id`` sont pris tels quels (une cellule vide ou faite d'espaces est
absente) ; ``blind`` ``true``/``false``, ``1``/``0`` ou booléen natif ; ``annotated_at`` en
ISO 8601 (date seule ou horodatage, ``Z`` admis) ramené en UTC, une date sans fuseau étant lue
comme UTC ; ``critique`` et ``rubric_version`` sont rognés. Une cellule vide vaut ``None``.
Cellule XLSX numérique : le texte qu'en écrirait l'export CSV du tableur (format standard), un
nombre entier sans décimale (``7`` ou ``7.0`` stocké donnent ``"7"``) ; une cellule CSV est du
texte, gardé tel quel (``"7.0"`` reste ``"7.0"``).
Le CSV est lu en UTF-8 (BOM toléré) ; le séparateur est celui de la ligne d'en-tête (virgule,
point-virgule ou tabulation, comme l'écrit un tableur en français). Le XLSX est lu en lecture
seule, première feuille, depuis les octets du fichier : rien n'est gardé ouvert (Windows).
"""

from __future__ import annotations

import csv
import hashlib
import io
from collections import Counter
from collections.abc import Iterator
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, cast

from openpyxl import load_workbook

from evaldojo.domain.measure import Annotation, HumanValue
from evaldojo.ports.annotation_source import ANNOTATION_COLUMNS, AnnotationLine, AnnotationsRead

_LABELS = ("true", "false", "undecidable")
_TRUE = ("true", "1")
_FALSE = ("false", "0")
_DELIMITERS = (",", ";", "\t")
_Cells = tuple[Any, ...]


class _Refusal(Exception):
    """Une ligne refusée ; le message est son motif."""


def _raw(value: Any) -> str | None:
    """Texte d'une cellule, sans rognage ; ``None`` si la cellule est vide."""
    if value is None:
        return None
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if isinstance(value, datetime | date):
        value = value.isoformat()
    return str(value)


def _text(value: Any) -> str | None:
    """Texte rogné d'une cellule, ``None`` si vide."""
    text = (_raw(value) or "").strip()
    return text or None


def _required(row: dict[str, Any], column: str) -> str:
    """Identifiant pris tel quel (AD-19) ; absent si la cellule est vide ou faite d'espaces."""
    text = _raw(row[column])
    if text is None or not text.strip():
        raise _Refusal(f"{column} : absent")
    return text


def _label(row: dict[str, Any]) -> HumanValue:
    text = _raw(row["label"])
    if text is None or not text.strip():
        raise _Refusal("label : absent")
    if text not in _LABELS:
        raise _Refusal(f"label : {text!r} hors de true, false, undecidable")
    return cast(HumanValue, text)


def _blind(row: dict[str, Any]) -> bool | None:
    value = row["blind"]
    if isinstance(value, bool):
        return value
    text = (_text(value) or "").lower()
    if not text:
        return None
    if text in _TRUE:
        return True
    if text in _FALSE:
        return False
    raise _Refusal(f"blind : {_text(value)!r} n'est pas un booléen (true, false, 1 ou 0)")


def _moment(row: dict[str, Any]) -> datetime | None:
    value = row["annotated_at"]
    if isinstance(value, datetime):
        moment = value
    elif isinstance(value, date):
        moment = datetime(value.year, value.month, value.day)
    else:
        text = _text(value)
        if text is None:
            return None
        try:
            moment = datetime.fromisoformat(text)
        except ValueError:
            raise _Refusal(f"annotated_at : {text!r} illisible (ISO 8601 attendu)") from None
    if moment.tzinfo is None:
        return moment.replace(tzinfo=UTC)
    return moment.astimezone(UTC)


def _annotation(row: dict[str, Any], dataset_id: str, batch_id: str) -> Annotation:
    annotation = Annotation(
        dataset_id=dataset_id,
        item_key=_required(row, "item_id"),
        annotator_id=_required(row, "annotator_id"),
        value=_label(row),
        critique=_text(row["critique"]),
        rubric_version=_text(row["rubric_version"]),
        annotated_at=_moment(row),
        blind=_blind(row),
        import_batch_id=batch_id,
    )
    # Le séparateur de la clé de dédoublonnage est refusé dans l'annotateur et la grille.
    for column, value in (
        ("annotator_id", annotation.annotator_id),
        ("rubric_version", annotation.rubric_version),
    ):
        if value is not None and "|" in value:
            raise _Refusal(f"{column} ne peut pas contenir « | » : {value!r}")
    return annotation


def _csv_rows(data: bytes) -> Iterator[_Cells]:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise _Unreadable("fichier illisible : le CSV doit être en UTF-8") from None
    first = text.split("\n", 1)[0]
    delimiter = max(_DELIMITERS, key=first.count)
    try:
        for cells in csv.reader(io.StringIO(text, newline=""), delimiter=delimiter):
            yield tuple(cells)
    except csv.Error as error:
        raise _Unreadable(f"fichier illisible : CSV invalide ({error})") from None


def _xlsx_rows(data: bytes) -> Iterator[_Cells]:
    try:
        workbook = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    except Exception as error:  # noqa: BLE001 - openpyxl lève des types variés
        raise _Unreadable(f"fichier illisible : XLSX invalide ({type(error).__name__})") from None
    try:
        sheet = workbook.worksheets[0] if workbook.worksheets else None
        if sheet is None:
            return
        rows = sheet.iter_rows(values_only=True)
        while True:
            try:
                cells = next(rows)
            except StopIteration:
                return
            except Exception as error:  # noqa: BLE001 - feuille corrompue : types variés
                raise _Unreadable(
                    f"fichier illisible : XLSX invalide ({type(error).__name__})"
                ) from None
            yield cells
    finally:
        workbook.close()


class _Unreadable(Exception):
    """Le fichier entier est refusé ; le message est son motif."""


def _blank(cells: _Cells) -> bool:
    return all(_text(cell) is None for cell in cells)


def _header_problem(header: list[str]) -> str | None:
    counts = Counter(header)
    missing = [name for name in ANNOTATION_COLUMNS if name not in counts]
    extra = sorted(name for name in counts if name not in ANNOTATION_COLUMNS)
    twice = sorted(name for name, count in counts.items() if count > 1)
    parts = []
    if missing:
        parts.append("colonnes manquantes : " + ", ".join(missing))
    if extra:
        parts.append("colonnes en trop : " + ", ".join(repr(name) for name in extra))
    if twice:
        parts.append("colonnes en double : " + ", ".join(twice))
    if not parts:
        return None
    return "en-têtes différents d'ed.annotation/1 (" + " ; ".join(parts) + ")"


class AnnotationSpreadsheet:
    """Le tableur ``path`` (``.csv`` ou ``.xlsx``) d'annotations du ``dataset`` ``dataset_id``."""

    def __init__(self, path: Path, dataset_id: str) -> None:
        self._path = path
        self._dataset_id = dataset_id

    def read_annotations(self, *, import_batch_id: str) -> AnnotationsRead:
        data = self._path.read_bytes()
        name = self._path.name
        sha = hashlib.sha256(data).hexdigest()
        try:
            rows = self._rows(data)
            return self._parse(rows, name, sha, import_batch_id)
        except _Unreadable as error:
            return AnnotationsRead(relative_path=name, file_sha256=sha, failure=str(error))

    def _rows(self, data: bytes) -> Iterator[_Cells]:
        suffix = self._path.suffix.lower()
        if suffix == ".csv":
            return _csv_rows(data)
        if suffix == ".xlsx":
            return _xlsx_rows(data)
        raise _Unreadable(
            f"format non pris en charge : {suffix or 'sans extension'} (.csv ou .xlsx)"
        )

    def _parse(self, rows: Iterator[_Cells], name: str, sha: str, batch_id: str) -> AnnotationsRead:
        first = next(rows, None)
        if first is None:
            raise _Unreadable("fichier vide : aucune ligne d'en-têtes")
        header = [_raw(cell) or "" for cell in first]
        while header and not header[-1]:
            header.pop()  # colonnes vides à droite, fréquentes dans un tableur
        if problem := _header_problem(header):
            raise _Unreadable(problem)
        lines = 0
        annotations: list[AnnotationLine] = []
        refusals: list[tuple[int, str]] = []
        for number, cells in enumerate(rows, start=2):
            if _blank(cells):
                continue
            lines += 1
            by_name = dict(zip(header, cells, strict=False))
            row = {column: by_name.get(column) for column in ANNOTATION_COLUMNS}
            if any(_text(cell) is not None for cell in cells[len(header) :]):
                refusals.append((number, "cellule hors des colonnes d'en-tête"))
                continue
            try:
                annotation = _annotation(row, self._dataset_id, batch_id)
            except _Refusal as error:
                refusals.append((number, str(error)))
            else:
                annotations.append(AnnotationLine(line=number, annotation=annotation))
        return AnnotationsRead(
            relative_path=name,
            file_sha256=sha,
            lines=lines,
            annotations=tuple(annotations),
            refusals=tuple(refusals),
        )
