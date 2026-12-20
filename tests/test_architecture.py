"""Règles d'architecture vérifiées par analyse du code source (AD-1, AD-23)."""

from __future__ import annotations

import ast
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
PACKAGE = SRC / "evaldojo"
MIGRATIONS = ROOT / "migrations"

THIRD_PARTY_BANNED_IN_CORE = (
    "fastapi",
    "starlette",
    "uvicorn",
    "sqlalchemy",
    "alembic",
    "pydantic_settings",
    "httpx",
    "anthropic",
    "openai",
    "google",
)
FORBIDDEN_LOCK_PACKAGES = (
    "langsmith",
    "kiln-ai",
    "ragas",
    "deepeval",
    "promptfoo",
    "inspect-ai",
    "langfuse",
    "litellm",
)


def _module_name(path: Path) -> str:
    parts = list(path.relative_to(SRC).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _imports(path: Path) -> set[str]:
    """Modules importés par un fichier, imports relatifs résolus en absolu."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    package = _module_name(path) if path.is_relative_to(SRC) else ""
    if path.name != "__init__.py":
        package = package.rpartition(".")[0]
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = package.split(".")
                base = base[: len(base) - (node.level - 1)]
                module = ".".join([*base, node.module] if node.module else base)
            else:
                module = node.module or ""
            found.add(module)
            found.update(f"{module}.{alias.name}" for alias in node.names)
    return found


def _project_modules() -> dict[str, set[str]]:
    return {_module_name(path): _imports(path) for path in sorted(PACKAGE.rglob("*.py"))}


def _layer(module: str) -> str:
    parts = module.split(".")
    return parts[1] if len(parts) > 1 else ""


def _within(imported: str, prefix: str) -> bool:
    return imported == prefix or imported.startswith(f"{prefix}.")


def import_violations(modules: dict[str, set[str]]) -> list[str]:
    """Liste les entorses à AD-1 dans un graphe ``module -> modules importés``."""
    allowed_project_layers = {
        "domain": {"domain"},
        "ports": {"domain", "ports"},
        "app": {"domain", "ports", "app"},
    }
    adapter_users = {"adapters", "web", "cli"}
    violations = []
    for module, imported_modules in modules.items():
        layer = _layer(module)
        for imported in sorted(imported_modules):
            if _within(imported, "evaldojo.adapters") and layer not in adapter_users:
                violations.append(f"{module} importe l'adaptateur {imported}")
            if layer not in allowed_project_layers:
                continue
            if _within(imported, "evaldojo") and imported != "evaldojo":
                target = _layer(imported)
                if target and target not in allowed_project_layers[layer]:
                    violations.append(f"{module} importe {imported}")
            if any(_within(imported, banned) for banned in THIRD_PARTY_BANNED_IN_CORE):
                violations.append(f"{module} importe {imported}")
    return violations


def test_project_import_tree_respects_ad1() -> None:
    modules = _project_modules()
    assert {"evaldojo.domain", "evaldojo.ports", "evaldojo.app", "evaldojo.cli"} <= modules.keys()
    assert import_violations(modules) == []


@pytest.mark.parametrize(
    ("module", "imported"),
    [
        ("evaldojo.domain.metrics.agreement", "evaldojo.app.ingest"),
        ("evaldojo.domain.hashing", "evaldojo.settings"),
        ("evaldojo.domain.hashing", "sqlalchemy.orm"),
        ("evaldojo.ports.store", "evaldojo.adapters.db"),
        ("evaldojo.app.ingest", "evaldojo.adapters.ingest.bench"),
        ("evaldojo.app.ingest", "evaldojo.web.app"),
        ("evaldojo.app.ingest", "fastapi"),
        ("evaldojo.settings", "evaldojo.adapters.db.engine"),
    ],
)
def test_import_rule_catches_violations(module: str, imported: str) -> None:
    assert import_violations({module: {imported}}) != []


@pytest.mark.parametrize(
    ("module", "imported"),
    [
        ("evaldojo.domain.metrics.agreement", "evaldojo.domain.hashing"),
        ("evaldojo.app.ingest", "evaldojo.ports.store"),
        ("evaldojo.app.ingest", "evaldojo.domain"),
        ("evaldojo.web.app", "evaldojo.adapters.db.migrations"),
        ("evaldojo.cli", "evaldojo.adapters.db.backup"),
        ("evaldojo.adapters.db.migrations", "evaldojo.adapters.db.engine"),
    ],
)
def test_import_rule_accepts_allowed_imports(module: str, imported: str) -> None:
    assert import_violations({module: {imported}}) == []


def _python_sources() -> list[Path]:
    return sorted([*PACKAGE.rglob("*.py"), *MIGRATIONS.rglob("*.py")])


def _calls_and_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            names.add(node.attr)
        elif isinstance(node, ast.Name):
            names.add(node.id)
    return names


def test_migrate_is_the_only_migration_path() -> None:
    """AD-23 : seul ``upgrade_to_head`` appelle Alembic, et seul ``evaldojo migrate`` l'appelle."""
    gateway = PACKAGE / "adapters" / "db" / "migrations.py"
    cli_module = PACKAGE / "cli.py"
    for path in _python_sources():
        imports = _imports(path)
        names = _calls_and_names(path)
        rel = path.relative_to(ROOT).as_posix()
        assert "create_all" not in names, f"{rel} appelle create_all"
        if path != gateway:
            assert "alembic.command" not in imports, f"{rel} importe alembic.command"
        if path not in (gateway, cli_module):
            assert "upgrade_to_head" not in names, f"{rel} lance une migration"

    cli_tree = ast.parse(cli_module.read_text(encoding="utf-8"))
    callers = {
        function.name
        for function in ast.walk(cli_tree)
        if isinstance(function, ast.FunctionDef)
        and any(
            isinstance(node, ast.Name) and node.id == "upgrade_to_head"
            for node in ast.walk(function)
        )
    }
    assert callers == {"cmd_migrate"}


def test_dependencies_are_pinned_and_locked() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    requirements = [
        *pyproject["project"]["dependencies"],
        *pyproject["dependency-groups"]["dev"],
    ]
    assert requirements
    assert all("==" in requirement for requirement in requirements), requirements

    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    locked = {package["name"]: package["version"] for package in lock["package"]}
    for requirement in requirements:
        name, version = requirement.split("==")
        assert locked[name] == version, name


def test_lockfile_excludes_market_tools() -> None:
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    names = {package["name"] for package in lock["package"]}
    assert names.isdisjoint(FORBIDDEN_LOCK_PACKAGES)


def test_gitattributes_and_gitignore() -> None:
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert "content/** text eol=lf" in attributes
    assert "_bmad-output/implementation-artifacts/run-autonome.md merge=union" in attributes
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".env" in ignored


def test_domain_metrics_is_pure() -> None:
    """Story 10.2 : ``domain.metrics`` n'importe ni base de données ni web, ni autre couche."""
    files = sorted((PACKAGE / "domain" / "metrics").rglob("*.py"))
    assert files
    for path in files:
        for imported in _imports(path):
            if _within(imported, "evaldojo"):
                assert _layer(imported) == "domain", f"{path.name} importe {imported}"
            assert not any(_within(imported, banned) for banned in THIRD_PARTY_BANNED_IN_CORE), (
                f"{path.name} importe {imported}"
            )


# --- AD-6 : seul app.ingest écrit les neuf tables de mesure -------------------------------

MEASURE_WRITER_MODULE = "evaldojo.adapters.db.measure_store"
SQL_WRITE_CONSTRUCTS = (
    "sqlalchemy.insert",
    "sqlalchemy.update",
    "sqlalchemy.delete",
    "sqlalchemy.dialects.sqlite.insert",
)


def _writer_methods() -> set[str]:
    from evaldojo.ports.measure_store import MeasureWriter

    return {name for name in vars(MeasureWriter) if name.startswith("add_")}


def measure_write_violations(sources: dict[str, str]) -> list[str]:
    """Entorses à AD-6 dans ``module -> code source``.

    Un appel à une méthode de ``MeasureWriter`` hors de ``evaldojo.app.ingest``, ou une
    construction SQL d'écriture hors du dépôt ``adapters.db.measure_store``.
    """
    methods = _writer_methods()
    violations = []
    for module, source in sources.items():
        tree = ast.parse(source)
        if not _within(module, "evaldojo.app.ingest"):
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    func = node.func
                    name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
                    if name in methods:
                        violations.append(f"{module} appelle {name}")
        if module != MEASURE_WRITER_MODULE:
            imported = _imports_of_tree(tree)
            for construct in SQL_WRITE_CONSTRUCTS:
                if construct in imported:
                    violations.append(f"{module} importe {construct}")
            for node in ast.walk(tree):
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr in {"insert", "update", "delete"}
                    and isinstance(node.func.value, ast.Attribute)
                    and isinstance(node.func.value.value, ast.Name)
                    and node.func.value.value.id == "schema"
                ):
                    violations.append(f"{module} écrit {node.func.value.attr}")
    return violations


def _imports_of_tree(tree: ast.AST) -> set[str]:
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module)
            found.update(f"{node.module}.{alias.name}" for alias in node.names)
    return found


def test_only_app_ingest_writes_measure_tables() -> None:
    assert {"add_verdicts", "add_import_batch", "add_labels"} <= _writer_methods()
    sources = {
        _module_name(path): path.read_text(encoding="utf-8")
        for path in sorted(PACKAGE.rglob("*.py"))
    }
    assert "evaldojo.app.ingest" in sources
    assert measure_write_violations(sources) == []


@pytest.mark.parametrize(
    ("module", "source"),
    [
        ("evaldojo.web.app", "store.add_verdicts(rows)"),
        ("evaldojo.cli", "writer.add_import_batch(batch)"),
        ("evaldojo.app.judge_exercise", "store.add_verdicts([v])"),
        ("evaldojo.adapters.ingest.bench", "from sqlalchemy import insert"),
        ("evaldojo.adapters.db.reports", "connection.execute(schema.verdict.delete())"),
    ],
)
def test_measure_write_rule_catches_violations(module: str, source: str) -> None:
    assert measure_write_violations({module: source}) != []


@pytest.mark.parametrize(
    ("module", "source"),
    [
        ("evaldojo.app.ingest", "store.add_verdicts(rows)"),
        ("evaldojo.app.ingest.bench", "store.add_import_batch(batch)"),
        (MEASURE_WRITER_MODULE, "from sqlalchemy import insert\nschema.verdict.insert()"),
        ("evaldojo.adapters.db.reports", "from sqlalchemy import select"),
    ],
)
def test_measure_write_rule_accepts_allowed_code(module: str, source: str) -> None:
    assert measure_write_violations({module: source}) == []


# --- Identifiants uuid7 et dates UTC --------------------------------------------------------

FORBIDDEN_ID_AND_CLOCK_NAMES = {"uuid1", "uuid3", "uuid4", "uuid5", "utcnow", "utcfromtimestamp"}


def test_ids_are_uuid7_and_clocks_are_utc() -> None:
    for path in _python_sources():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        rel = path.relative_to(ROOT).as_posix()
        names = _calls_and_names(path)
        assert names.isdisjoint(FORBIDDEN_ID_AND_CLOCK_NAMES), rel
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in {"now", "today"}
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id in {"datetime", "date"}
            ):
                assert node.args or node.keywords, f"{rel} : {node.func.attr}() sans fuseau"


def test_created_rows_get_uuid7_and_dates_are_stored_as_utc_iso() -> None:
    import dataclasses
    import uuid

    from evaldojo.adapters.db import schema
    from evaldojo.domain import measure
    from evaldojo.domain.ids import new_id

    created = (
        measure.ImportBatch,
        measure.JudgmentManifest,
        measure.Verdict,
        measure.Label,
        measure.Annotation,
        measure.CalibrationReport,
    )
    for record in created:
        id_field = {field.name: field for field in dataclasses.fields(record)}["id"]
        assert id_field.default_factory is new_id, record.__name__
    assert uuid.UUID(new_id()).version == 7

    for table in schema.metadata.tables.values():
        for column in table.columns:
            if column.name.endswith("_at"):
                assert isinstance(column.type, schema.UtcDateTime), f"{table.name}.{column.name}"
