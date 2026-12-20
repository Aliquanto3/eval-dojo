# Revue des versions et de l'adéquation des technologies — socle EvalDojo lot 1

Date de vérification : 2026-12-20. Fichier relu : `ARCHITECTURE-SPINE.md`, section « Stack » et technologies nommées ailleurs (AD-1 à AD-18, sections tests et interface).
Lecture seule : le socle n'a pas été modifié.

## Méthode

- Versions : `curl https://pypi.org/pypi/<paquet>/json` (champ `info.version`), htmx via `https://registry.npmjs.org/htmx.org/latest`.
- Python 3.14 : `uv run --no-project --python 3.14 python` (3.14.8, SQLite 3.53.1).
- `uuid.uuid7()` : exécuté sous 3.14.
- `google-genai` : import testé dans un environnement isolé avec `uv run --no-project --with google-genai`.
- `TID251` : règle lancée avec ruff 0.17.8 sur un fichier témoin, avec `banned-api` sur le module `json`.
- `krippendorff` 0.9.0 : tests réels avec valeurs manquantes (`np.nan`) aux niveaux ordinal, nominal et intervalle.

## Verdict

Les versions de la stack sont à jour au 2026-12-20 et les quatre points d'adéquation sont confirmés, sauf une réserve sur la licence de `krippendorff` à arbitrer avant de l'intégrer.

## Constats

1. **Versions Python (PyPI, vérifiées)** : FastAPI 0.168.3, Uvicorn 0.58.0, Jinja2 3.1.6, SQLAlchemy 2.1.10, Alembic 1.20.1, Pydantic 2.14.4, pydantic-settings 2.16.4, anthropic 2.23.0, openai 3.74.1, google-genai 3.12.0, httpx 0.29.0, krippendorff 0.9.0, openpyxl 3.1.5, pytest 9.2.0, ruff 0.17.8, python-multipart 0.0.37, NumPy 2.5.5, SciPy 1.18.1, statsmodels 0.15.0 : conformes au socle.
2. **htmx** : 2.0.11 est la dernière version npm, conforme.
3. **CPython 3.14.8** : confirmé par `uv` (3.14.8 installé). Ce n'est pas un paquet PyPI, donc la vérification passe par `uv`, pas par PyPI.
4. **SQLite « livré avec CPython 3.14.8 »** : confirmé, la version embarquée est 3.53.1. Le socle ne fige pas de numéro, donc rien à corriger.
5. **uuid.uuid7()** : existe dans la bibliothèque standard de Python 3.14. Testé : `uuid.uuid7()` renvoie `01a29467-cf07-7089-938a-6c089f9191d9`. Adéquat pour AD-« identifiants ».
6. **google-genai** : le paquet s'importe bien sous `google.genai` (version 3.12.0 testée, module `google/genai/__init__.py`). Adéquat pour la règle « seul `evaldojo.adapters.llm` importe `google.genai` ».
7. **TID251 (banned-api)** : la règle existe dans ruff 0.17.8 et fonctionne. Configuration testée : `[tool.ruff.lint] select = ["TID251"]` et `[tool.ruff.lint.flake8-tidy-imports.banned-api] "json".msg = "..."`. Un `import json` est bien signalé. Adéquat pour la règle de dépendance du domaine (`evaldojo.domain` n'importe ni fastapi, ni sqlalchemy, ni SDK) ; à noter : la clé de configuration est `lint.flake8-tidy-imports.banned-api`, pas `banned-api` seul, à reporter dans le `pyproject.toml` lors de l'implémentation.
8. **krippendorff 0.9.0 — valeurs manquantes** : `np.nan` est accepté aux trois niveaux (ordinal, nominal, interval). Test sur des données avec désaccords : ordinal 0,427, nominal 0,198. Les données doivent être en `float` : un tableau `dtype=object` lève `ValueError: Don't know how to construct value domain for dtype kind O`. Une colonne sans variation lève `ValueError: There has to be more than one value in the domain.` À documenter dans AD sur les métriques : le cas « une seule valeur » doit être géré avant l'appel.
9. **krippendorff — licence (à arbitrer)** : les classifiers PyPI déclarent `License :: OSI Approved :: GNU General Public License v3 (GPLv3)`, mais le champ `License` des métadonnées et le champ `license` de l'API PyPI sont vides. La licence réelle n'est donc pas établie par le paquet. Si le projet doit rester permissif, cette dépendance est un risque : à lever avant d'intégrer `krippendorff` (vérifier le dépôt source ou demander l'avis d'Anaël).
10. **Épinglage** : le socle donne des versions exactes pour des SDK fournisseurs. Le socle est cohérent avec PyPI au 2026-12-20 ; l'historique de publication de ces paquets n'a pas été examiné, donc aucune affirmation sur leur rythme de sortie.
11. **Prérequis Python** : `anthropic` et `openai` exigent Python >= 3.10, compatible avec 3.14. `krippendorff` déclare Python >= 3.11 ; compatible.
12. **Non vérifié** : `numpy`/`scipy`/`statsmodels` n'ont pas été testés à l'import sous 3.14 ; seule leur version publiée sur PyPI est confirmée. `openpyxl` n'a pas été testé en lecture XLSX.

## Affirmations non vérifiables ou à reformuler

- Le socle ne dit pas comment la licence de `krippendorff` est établie : voir constat 9.
- Les noms de champs PyPI `info.license` sont parfois vides sur les paquets récents ; ne pas s'y fier seul pour la licence.

## Fichiers

- Rapport : `C:\Users\Utilisateur\Documents\GitHub\eval-dojo\_bmad-output\planning-artifacts\architecture\architecture-EvalDojo-2026-12-20\reviews\review-versions.md`
- Socle relu (non modifié) : `C:\Users\Utilisateur\Documents\GitHub\eval-dojo\_bmad-output\planning-artifacts\architecture\architecture-EvalDojo-2026-12-20\ARCHITECTURE-SPINE.md`
