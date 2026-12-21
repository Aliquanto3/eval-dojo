"""Commandes ``evaldojo`` : racine de composition côté ligne de commande (AD-1, AD-23).

Les stories d'import ajoutent leurs sous-commandes à ``import`` via ``_add_import_commands``.
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

import uvicorn
from sqlalchemy.exc import DatabaseError

from evaldojo import __version__
from evaldojo.adapters.db.backup import backup_database
from evaldojo.adapters.db.engine import create_db_engine
from evaldojo.adapters.db.measure_reader import SqlMeasureReader
from evaldojo.adapters.db.measure_store import SqlMeasureSession
from evaldojo.adapters.db.migrations import MigrationsNotFoundError, upgrade_to_head
from evaldojo.adapters.ingest.annotations import AnnotationSpreadsheet
from evaldojo.adapters.ingest.bench import BenchDirectory
from evaldojo.adapters.ingest.calibration import CalibrationFiles
from evaldojo.adapters.ingest.git_repo import GitAncestry
from evaldojo.app.ingest.annotations import AnnotationFileReport, import_annotations
from evaldojo.app.ingest.bench import FolderReport, import_bench_judgments, retry_judgment_batch
from evaldojo.app.ingest.calibration import (
    CalibrationFileReport,
    import_bench_calibration,
    retry_calibration_batch,
)
from evaldojo.app.ingest.reimport import RetryError, batch_to_retry
from evaldojo.domain.import_batches import is_calibration_report_path, is_labels_path
from evaldojo.ports.bench_source import BenchDataError
from evaldojo.settings import Settings
from evaldojo.web.app import DatabaseNotReadyError, create_app, ensure_database_ready

Handler = Callable[[argparse.Namespace, Settings], int]


def _print(message: str) -> None:
    print(message)


def _error(message: str) -> None:
    print(message, file=sys.stderr)


def cmd_migrate(_args: argparse.Namespace, settings: Settings) -> int:
    database = settings.database_path
    if database.is_file():
        copy = backup_database(database, settings.backups_dir)
        _print(f"Sauvegarde avant migration : {copy}")
    status = upgrade_to_head(database)
    _print(f"Base à jour ({', '.join(status.current)}) : {database}")
    return 0


def cmd_backup(_args: argparse.Namespace, settings: Settings) -> int:
    try:
        copy = backup_database(settings.database_path, settings.backups_dir)
    except FileNotFoundError:
        _error(f"Aucune base à sauvegarder : {settings.database_path}")
        return 1
    _print(f"Sauvegarde écrite : {copy}")
    return 0


def cmd_serve(_args: argparse.Namespace, settings: Settings) -> int:
    try:
        ensure_database_ready(settings)
    except DatabaseNotReadyError as error:
        _error(str(error))
        return 1
    uvicorn.run(create_app(settings), host=settings.host, port=settings.port, log_config=None)
    return 0


def cmd_import_without_source(args: argparse.Namespace, settings: Settings) -> int:
    if args.retry is not None:
        return cmd_import_retry(args, settings)
    if args.retry_data is not None or args.retry_bench_repo is not None:
        _error("--data et --bench-repo du groupe import ne servent qu'avec --retry.")
        return 1
    _error("Précisez la source de l'import : evaldojo import bench (voir --help).")
    return 1


_STATUS_LABELS = {
    "committed": "importé",
    "failed": "refusé",
    "skipped": "sauté",
    "ignored": "ignoré",
    "refused": "refusé",
}
_FAILING = {"failed", "refused"}


def _print_folder_report(report: FolderReport) -> None:
    if report.message is not None:
        _print(f"{report.folder} : {_STATUS_LABELS[report.status]} ({report.message})")
        for warning in report.warnings:  # rejeu ignoré resté à part (story 10.1)
            _print(f"  avertissement : {warning}")
        return
    _print(
        f"{report.folder} : {_STATUS_LABELS[report.status]}, "
        f"{report.accepted} acceptée(s), {report.refused} refusée(s)"
    )
    for reason in report.reasons:
        _print(f"  refus : {reason}")
    for warning in report.warnings:
        _print(f"  avertissement : {warning}")


def _print_calibration_report(report: CalibrationFileReport) -> None:
    line = f"{report.file} : {_STATUS_LABELS[report.status]}"
    if report.message is not None:
        line += f" ({report.message})"
    if report.status in {"committed", "failed"} or report.already_imported or report.refused:
        line += f", {report.accepted} acceptée(s), {report.refused} refusée(s)"
        if report.already_imported:
            line += f", {report.already_imported} déjà importée(s)"
        if report.other_campaign or report.to_label:
            line += f", {report.other_campaign} d'une autre campagne, {report.to_label} à étiqueter"
    _print(line)
    for reason in report.reasons:
        _print(f"  refus : {reason}")
    for warning in report.warnings:
        _print(f"  avertissement : {warning}")


def cmd_import_annotations(args: argparse.Namespace, settings: Settings) -> int:
    if not args.file.is_file():
        _error(f"Fichier d'annotations introuvable : {args.file}")
        return 1
    try:
        ensure_database_ready(settings)
    except DatabaseNotReadyError as error:
        _error(str(error))
        return 1
    engine = create_db_engine(settings.database_path)
    try:
        report = import_annotations(
            AnnotationSpreadsheet(args.file, args.dataset),
            SqlMeasureSession(engine),
            SqlMeasureReader(engine),
            dataset_id=args.dataset,
            replace=args.replace,
        )
    finally:
        engine.dispose()
    _print_annotation_report(report, args.dataset)
    return 1 if report.status in _FAILING else 0


def _print_annotation_report(report: AnnotationFileReport, dataset_id: str) -> None:
    line = f"Dataset {dataset_id}, {report.file} : {_STATUS_LABELS[report.status]}"
    if report.message is not None:
        line += f" ({report.message})"
    if report.status in {"committed", "failed"}:
        line += f", {report.accepted} acceptée(s), {report.refused} refusée(s)"
    _print(line)
    for reason in report.reasons:
        _print(f"  refus : {reason}")
    for warning in report.warnings:
        _print(f"  avertissement : {warning}")


def cmd_import_bench(args: argparse.Namespace, settings: Settings) -> int:
    try:
        ensure_database_ready(settings)
    except DatabaseNotReadyError as error:
        _error(str(error))
        return 1
    try:
        source = BenchDirectory(args.data, args.campaign, args.bench_commit)
        folders = source.judgment_folders()
    except BenchDataError as error:
        _error(str(error))
        return 1
    if not folders:
        _error(f"Aucun dossier judgment-<juge>/ dans {source.campaign_dir}")
        return 1
    ancestry = GitAncestry(args.bench_repo) if args.bench_repo is not None else None
    engine = create_db_engine(settings.database_path)
    try:
        reports = import_bench_judgments(
            source,
            SqlMeasureSession(engine),
            SqlMeasureReader(engine),
            campaign_id=args.campaign,
            bench_commit=args.bench_commit,
            ancestry=ancestry,
            replace=args.replace,
        )
        calibration = import_bench_calibration(
            CalibrationFiles(args.data, args.campaign, args.bench_commit),
            SqlMeasureSession(engine),
            SqlMeasureReader(engine),
            campaign_id=args.campaign,
            bench_commit=args.bench_commit,
            replace=args.replace,
        )
    finally:
        engine.dispose()
    _print(f"Campagne {args.campaign} au commit {args.bench_commit} :")
    for report in reports:
        _print_folder_report(report)
    for file_report in calibration:
        _print_calibration_report(file_report)
    failing = any(report.status in _FAILING for report in (*reports, *calibration))
    return 1 if failing else 0


def cmd_import_retry(args: argparse.Namespace, settings: Settings) -> int:
    """``import --retry <lot>`` : rejoue le fichier corrigé d'un lot ``failed`` (AD-9)."""
    if args.retry_data is None:
        _error("--retry demande --data, la racine des données du banc.")
        return 1
    try:
        ensure_database_ready(settings)
    except DatabaseNotReadyError as error:
        _error(str(error))
        return 1
    repo = args.retry_bench_repo
    ancestry = GitAncestry(repo) if repo is not None else None
    engine = create_db_engine(settings.database_path)
    try:
        reader = SqlMeasureReader(engine)
        batch = batch_to_retry(reader, args.retry)
        assert batch.campaign_id is not None and batch.bench_commit is not None
        source = BenchDirectory(args.retry_data, batch.campaign_id, batch.bench_commit)
        if is_labels_path(batch.relative_path) or is_calibration_report_path(batch.relative_path):
            files = CalibrationFiles(args.retry_data, batch.campaign_id, batch.bench_commit)
            file_report = retry_calibration_batch(
                files, SqlMeasureSession(engine), reader, args.retry
            )
            report = None
        else:
            report = retry_judgment_batch(
                source, SqlMeasureSession(engine), reader, args.retry, ancestry=ancestry
            )
    except (RetryError, BenchDataError) as error:
        _error(str(error))
        return 1
    finally:
        engine.dispose()
    _print(f"Reprise du lot {args.retry} ({batch.relative_path}) :")
    if report is None:
        _print_calibration_report(file_report)
        return 1 if file_report.status in _FAILING else 0
    _print_folder_report(report)
    return 1 if report.status in _FAILING else 0


def _add_import_commands(subparsers: argparse._SubParsersAction) -> None:
    """Sous-commandes d'import : ``bench`` (8.3 à 8.5), ``annotations`` (8.6)."""
    bench = subparsers.add_parser(
        "bench", help="importe les jugements d'une campagne du banc (rôle A)"
    )
    bench.add_argument("--campaign", required=True, help="identifiant de la campagne")
    bench.add_argument(
        "--bench-commit", required=True, help="commit du banc qui a produit les données"
    )
    bench.add_argument(
        "--data",
        required=True,
        type=Path,
        help="racine des données du banc ($QUALITY_BENCH_DATA), qui contient campaigns/",
    )
    bench.add_argument(
        "--bench-repo",
        type=Path,
        default=None,
        help="clone du banc : vérifie que code_commit est un ancêtre de --bench-commit",
    )
    bench.add_argument(
        "--replace",
        action="store_true",
        help="remplace un lot importé dont les données ont changé sous le même --bench-commit",
    )
    bench.set_defaults(handler=cmd_import_bench)

    annotations = subparsers.add_parser(
        "annotations", help="importe les annotations d'un tableur (CSV UTF-8 ou XLSX)"
    )
    annotations.add_argument(
        "--dataset", required=True, help="identifiant du dataset annoté (jamais déduit)"
    )
    annotations.add_argument(
        "--file",
        required=True,
        type=Path,
        help="tableur .csv ou .xlsx aux colonnes d'ed.annotation/1",
    )
    annotations.add_argument(
        "--replace",
        action="store_true",
        help="remplace un tableur importé dont le contenu a changé sous le même nom",
    )
    annotations.set_defaults(handler=cmd_import_annotations)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="evaldojo",
        description="EvalDojo : se former à l'évaluation d'IA générative.",
    )
    parser.add_argument("--version", action="version", version=f"evaldojo {__version__}")
    commands = parser.add_subparsers(dest="command", metavar="COMMANDE")

    serve = commands.add_parser("serve", help="démarre l'application web en local")
    serve.set_defaults(handler=cmd_serve)

    migrate = commands.add_parser(
        "migrate", help="crée ou met à jour la base (sauvegarde d'abord une base existante)"
    )
    migrate.set_defaults(handler=cmd_migrate)

    backup = commands.add_parser("backup", help="sauvegarde la base sous backups/")
    backup.set_defaults(handler=cmd_backup)

    import_parser = commands.add_parser("import", help="importe des données dans la base")
    import_parser.add_argument(
        "--retry", metavar="LOT", default=None, help="rejoue le fichier corrigé d'un lot failed"
    )
    import_parser.add_argument(
        "--data",
        dest="retry_data",
        type=Path,
        default=None,
        help="avec --retry : racine des données du banc, qui contient campaigns/",
    )
    import_parser.add_argument(
        "--bench-repo",
        dest="retry_bench_repo",
        type=Path,
        default=None,
        help="avec --retry : clone du banc, vérifie que code_commit est un ancêtre du commit",
    )
    import_parser.set_defaults(handler=cmd_import_without_source)
    _add_import_commands(import_parser.add_subparsers(dest="import_kind", metavar="SOURCE"))
    return parser


def _use_utf8_when_redirected() -> None:
    """Sortie redirigée (CI, tube) : UTF-8 plutôt que la page de code locale de Windows."""
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty() and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def main(argv: Sequence[str] | None = None) -> int:
    _use_utf8_when_redirected()
    parser = build_parser()
    args = parser.parse_args(argv)
    handler: Handler | None = getattr(args, "handler", None)
    if handler is None:
        parser.print_help()
        return 0
    settings = Settings()
    try:
        return handler(args, settings)
    except MigrationsNotFoundError as error:
        _error(str(error))
        return 1
    except sqlite3.DatabaseError, DatabaseError:
        _error(f"Ce fichier n'est pas une base SQLite lisible : {settings.database_path}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
