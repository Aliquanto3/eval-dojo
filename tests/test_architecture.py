"""Règles d'architecture vérifiées par analyse du code source (AD-1, AD-23)."""

from __future__ import annotations

import ast
import re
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
SCHEMA_MODULE = "evaldojo.adapters.db.schema"
SQL_WRITE_NAMES = frozenset({"insert", "update", "delete"})


def _writer_methods() -> set[str]:
    from evaldojo.ports.measure_store import MeasureWriter

    return {
        name for name in vars(MeasureWriter) if name.startswith("add_") or name == "delete_batch"
    }


def _measure_tables() -> tuple[str, ...]:
    from evaldojo.adapters.db.schema import MEASURE_TABLES

    return MEASURE_TABLES


def _textual_write_pattern(tables: tuple[str, ...]) -> re.Pattern[str]:
    names = "|".join(tables)
    return re.compile(
        r"\b(?:insert(?:\s+or\s+\w+)?\s+into|replace\s+into|update(?:\s+or\s+\w+)?"
        rf"|delete\s+from)\s+(?:main\.)?[\"'`\[]?(?:{names})\b",
        re.IGNORECASE,
    )


def _resolve(module: str, is_package: bool, node: ast.ImportFrom) -> str:
    if not node.level:
        return node.module or ""
    base = module.split(".") if is_package else module.split(".")[:-1]
    base = base[: len(base) - (node.level - 1)]
    return ".".join([*base, node.module] if node.module else base)


def _bindings(module: str, is_package: bool, tree: ast.AST, tables: tuple[str, ...]):
    """Noms liés à un module ``sqlalchemy``, au module ``schema``, à une table de mesure,
    et fonctions d'écriture importées de ``sqlalchemy`` ; plus les modules importés."""
    sa_modules: set[str] = set()
    schema_modules: set[str] = {"schema"}  # nom usuel, même importé autrement
    table_names: set[str] = set()
    write_functions: set[str] = set()
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported.add(alias.name)
                bound = alias.asname or alias.name.split(".")[0]
                if alias.name == SCHEMA_MODULE and alias.asname:
                    schema_modules.add(bound)
                elif _within(alias.name, "sqlalchemy"):
                    sa_modules.add(bound)
                elif _within(SCHEMA_MODULE, alias.name):
                    schema_modules.add(bound)  # chemin complet evaldojo.adapters.db.schema
        elif isinstance(node, ast.ImportFrom):
            source = _resolve(module, is_package, node)
            imported.add(source)
            for alias in node.names:
                full = f"{source}.{alias.name}"
                imported.add(full)
                bound = alias.asname or alias.name
                if full == SCHEMA_MODULE:
                    schema_modules.add(bound)
                elif source == SCHEMA_MODULE and alias.name in tables:
                    table_names.add(bound)
                elif _within(source, "sqlalchemy"):
                    if alias.name in SQL_WRITE_NAMES:
                        write_functions.add(bound)
                    else:
                        sa_modules.add(bound)
    return sa_modules, schema_modules, table_names, write_functions, imported


def _root(node: ast.expr) -> ast.expr:
    while isinstance(node, ast.Attribute | ast.Subscript | ast.Call):
        node = node.func if isinstance(node, ast.Call) else node.value
    return node


def measure_write_violations(
    sources: dict[str, str], packages: frozenset[str] = frozenset()
) -> list[str]:
    """Entorses à AD-6 dans ``module -> code source`` (``packages`` : modules ``__init__``).

    - un appel à une méthode de ``MeasureWriter`` hors de ``evaldojo.app.ingest`` ;
    - un import de ``adapters.db.schema`` hors de ``evaldojo.adapters.db`` ;
    - hors du dépôt ``adapters.db.measure_store`` : ``insert``, ``update`` ou ``delete``
      de SQLAlchemy sur une table de mesure (``schema.verdict.insert()``,
      ``sa.insert(verdict)``, ``delete(table("label"))``…), ou un SQL textuel
      ``INSERT``, ``UPDATE``, ``DELETE`` ou ``REPLACE`` sur l'une d'elles.
    """
    methods = _writer_methods()
    tables = _measure_tables()
    textual = _textual_write_pattern(tables)
    violations = []
    for module, source in sources.items():
        tree = ast.parse(source)
        sa_modules, schema_modules, table_names, write_functions, imported = _bindings(
            module, module in packages, tree, tables
        )
        if not _within(module, "evaldojo.app.ingest"):
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    func = node.func
                    name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
                    if name in methods:
                        violations.append(f"{module} appelle {name}")
        if not _within(module, "evaldojo.adapters.db") and any(
            _within(name, SCHEMA_MODULE) for name in imported
        ):
            violations.append(f"{module} importe {SCHEMA_MODULE}")
        if module == MEASURE_WRITER_MODULE:
            continue

        tainted = set(table_names)

        def refers_to_table(
            expr: ast.AST, tainted: set[str] = tainted, schema_modules: set[str] = schema_modules
        ) -> bool:
            for sub in ast.walk(expr):
                if isinstance(sub, ast.Name) and sub.id in tainted:
                    return True
                if isinstance(sub, ast.Constant) and sub.value in tables:
                    return True
                if (
                    isinstance(sub, ast.Attribute)
                    and sub.attr in tables
                    and isinstance(_root(sub), ast.Name)
                    and _root(sub).id in schema_modules
                ):
                    return True
            return False

        for _ in range(3):  # alias simples : t = schema.verdict ; insert(t)
            for node in ast.walk(tree):
                if isinstance(node, ast.Assign | ast.AnnAssign) and node.value is not None:
                    targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                    if refers_to_table(node.value):
                        tainted.update(t.id for t in targets if isinstance(t, ast.Name))

        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if textual.search(node.value):
                    violations.append(f"{module} écrit en SQL textuel : {node.value[:60]!r}")
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            arguments = [*node.args, *(keyword.value for keyword in node.keywords)]
            if isinstance(func, ast.Name) and func.id in write_functions:
                is_sa_write = True
            elif isinstance(func, ast.Attribute) and func.attr in SQL_WRITE_NAMES:
                root = _root(func.value)
                is_sa_write = isinstance(root, ast.Name) and root.id in sa_modules
                if not is_sa_write and refers_to_table(func.value):
                    violations.append(f"{module} appelle .{func.attr}() sur une table de mesure")
                    continue
            else:
                continue
            if is_sa_write and any(refers_to_table(argument) for argument in arguments):
                violations.append(f"{module} écrit une table de mesure par SQLAlchemy")
    return violations


def test_only_app_ingest_writes_measure_tables() -> None:
    assert {"add_verdicts", "add_import_batch", "add_labels"} <= _writer_methods()
    paths = sorted(PACKAGE.rglob("*.py"))
    sources = {_module_name(path): path.read_text(encoding="utf-8") for path in paths}
    packages = frozenset(_module_name(path) for path in paths if path.name == "__init__.py")
    assert "evaldojo.app.ingest" in sources
    assert measure_write_violations(sources, packages) == []


@pytest.mark.parametrize(
    ("module", "source"),
    [
        ("evaldojo.web.app", "store.add_verdicts(rows)"),
        ("evaldojo.cli", "writer.add_import_batch(batch)"),
        ("evaldojo.app.judge_exercise", "store.add_verdicts([v])"),
        ("evaldojo.adapters.db.reports", "connection.execute(schema.verdict.delete())"),
        # Contournements relevés en revue (second avis) :
        (
            "evaldojo.adapters.db.reports",
            "import sqlalchemy as sa\nfrom evaldojo.adapters.db import schema\n"
            "connection.execute(sa.insert(schema.verdict))",
        ),
        (
            "evaldojo.adapters.db.reports",
            "from evaldojo.adapters.db.schema import verdict\nconnection.execute(verdict.insert())",
        ),
        (
            "evaldojo.adapters.db.reports",
            "from sqlalchemy import text\n"
            "connection.execute(text('INSERT INTO verdict (id) VALUES (:id)'))",
        ),
        # Variantes :
        ("evaldojo.adapters.db.reports", "from .schema import label as t\nt.update()"),
        (
            "evaldojo.adapters.db.reports",
            "from sqlalchemy.dialects.sqlite import insert\nfrom . import schema\n"
            "insert(schema.item).on_conflict_do_nothing()",
        ),
        (
            "evaldojo.adapters.db.reports",
            "from sqlalchemy import delete, table\nconnection.execute(delete(table('annotation')))",
        ),
        (
            "evaldojo.adapters.db.reports",
            "import sqlalchemy\nfrom evaldojo.adapters.db import schema\n"
            "target = schema.metadata.tables['import_batch']\n"
            "connection.execute(sqlalchemy.update(target))",
        ),
        ("evaldojo.adapters.db.reports", "connection.exec_driver_sql('delete from dataset')"),
        ("evaldojo.adapters.db.reports", "sql = 'UPDATE OR IGNORE \"item\" SET x = 1'"),
        ("evaldojo.adapters.ingest.bench", "from evaldojo.adapters.db import schema"),
        ("evaldojo.web.app", "import evaldojo.adapters.db.schema as s"),
        ("evaldojo.cli", "from evaldojo.adapters.db.schema import metadata"),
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
        (MEASURE_WRITER_MODULE, "connection.execute(text('INSERT INTO verdict DEFAULT VALUES'))"),
        (
            "evaldojo.adapters.db.reports",
            "from sqlalchemy import select\nfrom . import schema\n"
            "connection.execute(select(schema.verdict))",
        ),
        ("evaldojo.adapters.db.calls", "from sqlalchemy import insert\ninsert(llm_call)"),
        ("evaldojo.adapters.db.calls", "row.update(status='item')\ncounts.update(verdict=1)"),
        ("evaldojo.web.app", "message = 'Mettez à jour le jeu : update dataset_cache'"),
    ],
)
def test_measure_write_rule_accepts_allowed_code(module: str, source: str) -> None:
    assert measure_write_violations({module: source}) == []


# --- AD-9 : --replace est le seul cas de suppression (story 8.5) ------------------------------

DELETE_CALLS = frozenset({"delete", "delete_batch", "exec_driver_sql"})
TEXTUAL_DELETE = re.compile(r"\b(?:delete\s+from|drop\s+table|truncate)\b", re.IGNORECASE)
ALLOWED_DELETIONS = {
    "evaldojo.adapters.db.measure_store.SqlMeasureWriter.delete_batch : delete",
    "evaldojo.app.ingest.reimport.batch_transaction : delete_batch",
}


def deletion_sites(sources: dict[str, str]) -> set[str]:
    """``module.fonction : appel`` de chaque suppression : appel nommé ``delete``,
    ``delete_batch`` ou ``exec_driver_sql`` (alias d'import compris), ou SQL textuel
    ``DELETE FROM``."""
    sites: set[str] = set()

    def visit(node: ast.AST, scope: str, aliases: dict[str, str]) -> None:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            scope = f"{scope}.{node.name}"
        if isinstance(node, ast.Call):
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
            name = aliases.get(name, name)
            if name in DELETE_CALLS:
                sites.add(f"{scope} : {name}")
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if TEXTUAL_DELETE.search(node.value):
                sites.add(f"{scope} : SQL {node.value[:40]!r}")
        for child in ast.iter_child_nodes(node):
            visit(child, scope, aliases)

    for module, source in sources.items():
        tree = ast.parse(source)
        aliases = {
            alias.asname: alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
            for alias in node.names
            if alias.asname is not None
        }
        visit(tree, module, aliases)
    return sites


def test_replace_is_the_only_deletion() -> None:
    sources = {
        _module_name(path): path.read_text(encoding="utf-8")
        for path in sorted(PACKAGE.rglob("*.py"))
    }
    assert deletion_sites(sources) == ALLOWED_DELETIONS


@pytest.mark.parametrize(
    "source",
    [
        "def purge(c):\n    c.execute(delete(schema.verdict))",
        "def purge(c):\n    c.execute(text('DELETE FROM label'))",
        "def purge(c):\n    c.exec_driver_sql('select 1')",
        "def again(w):\n    w.delete_batch('x', successor_id='y')",
        "from sqlalchemy import delete as purge\ndef p(c):\n    c.execute(purge(schema.label))",
        "SQL = 'drop table item'",
    ],
)
def test_deletion_rule_catches_other_deletions(source: str) -> None:
    assert deletion_sites({"evaldojo.adapters.db.reports": source}) != set()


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
