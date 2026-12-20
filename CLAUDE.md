# EvalDojo

Application pédagogique pour se former à l'évaluation d'IA générative : pipelines d'évaluation, LLM juges et leurs consignes, jeux de données, évaluation du RAG et de la recherche documentaire, données et évaluation pour le fine-tuning de LLM. Usage en autoformation d'abord, puis pour d'autres apprenants, en autonomie ou en atelier.

## État
Développement du lot 1 (BMAD : `_bmad/`, sorties dans `_bmad-output/`). Stack et règles d'architecture : `_bmad-output/planning-artifacts/architecture/architecture-EvalDojo-2026-12-20/ARCHITECTURE-SPINE.md` (Python 3.14, FastAPI, SQLAlchemy, Alembic, SQLite). Couches `src/evaldojo/{domain,ports,app,adapters,web}` + `cli.py` (AD-1) ; données sous `EVALDOJO_DATA_DIR`, migrations par `evaldojo migrate` seulement (AD-23).

## Conventions
- Le processus de développement suit la méthode BMAD. Documents en français.
- Code et identifiants en anglais, textes d'interface et contenus pédagogiques en français par défaut.
- Si la stack est Python : `uv` pour tout (`uv add`, `uv run`), jamais pip ; `ruff` et `pytest`.

## Commandes
- Installation : `uv sync` ; application : `uv run evaldojo --help` (`serve`, `migrate`, `backup`, `import`).
- Lint : `uv run ruff check` et `uv run ruff format --check`.
- Tests : `uv run pytest -q --tb=short` ; lockfile : `uv lock --check`.
- Contrôle rapide de fin de story : `uv run python .claude/cost-kit/controle_rapide.py` (ruff puis pytest).
