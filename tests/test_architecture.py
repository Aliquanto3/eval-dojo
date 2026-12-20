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
