---
name: 'EvalDojo — lot 1'
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: 'monolithe modulaire hexagonal (ports et adaptateurs)'
scope: 'Application locale mono-utilisateur qui sert le module 1 « Mesurer la mesure », conçue pour passer à l’hébergé sans réécriture'
status: final
created: '2026-12-20'
updated: '2026-12-20'
binds: [CAP-1, CAP-2, CAP-3, CAP-4, CAP-5, CAP-6, CAP-7, CAP-8, CAP-9, CAP-10, CAP-11, CAP-12, CAP-13, CAP-14]
sources:
  - ../../../specs/spec-eval-dojo-lot-1/SPEC.md
companions:
  - ../../../specs/spec-eval-dojo-lot-1/roles-du-juge.md
  - ../../../specs/spec-eval-dojo-lot-1/donnees-et-formats.md
  - ../../../specs/spec-eval-dojo-lot-1/protocole-validation-juge.md
  - ../../../specs/spec-eval-dojo-lot-1/carte-outils-module-1.md
  - ../../../forge/eval-dojo/positionnement/protocole.md
---

# Architecture Spine — EvalDojo, lot 1

## Design Paradigm

Monolithe modulaire **hexagonal** : un seul processus Python, un domaine pur au centre, des ports (`typing.Protocol`) implémentés par des adaptateurs. Le web, la base, les fournisseurs de LLM et les formats d’import sont des adaptateurs interchangeables.

| Couche | Paquet | Contient |
| --- | --- | --- |
| Domaine | `evaldojo.domain` | `metrics`, `pedagogy` (classement, adaptatif, panel), `instruments`, `prompts` (rendu), `hashing`, `cost`. Aucune E/S. |
| Ports | `evaldojo.ports` | `LLMClient`, dépôts (`Store`), `ContentSource`, `Identity`, `Clock`. |
| Application | `evaldojo.app` | Cas d’usage : `lessons`, `placement`, `grading`, `judge_exercise`, `interview`, `corrector_validation`, `decision_note`, `ingest`, `evidence`, `llm_gateway`, `runner`. |
| Adaptateurs | `evaldojo.adapters.{llm,db,content,ingest,identity}` | SDK des fournisseurs, SQLAlchemy, chargeur de contenu, analyseurs de formats, identité locale. |
| Entrée | `evaldojo.web`, `evaldojo.cli` | Routes FastAPI, gabarits Jinja2 + htmx ; commandes `serve`, `migrate`, `backup`, `import`, `pack`. Racine de composition. |

```mermaid
flowchart LR
  web[web / cli<br/>racine de composition] --> app
  web --> adapters
  app --> domain
  app --> ports
  adapters --> ports
  adapters --> domain
```

Sens unique : `domain` n’importe rien d’autre du projet ; `app` n’importe que `domain` et `ports` ; seuls `web` et `cli` instancient des adaptateurs.

## Invariants & Rules

### AD-1 — Frontières du monolithe hexagonal

- **Binds:** all
- **Prevents:** une règle pédagogique ou une métrique liée à FastAPI, SQLAlchemy ou un SDK, à réécrire à l’hébergé ; un outil du marché glissé dans la pile.
- **Rule:** `evaldojo.domain` n’importe ni `fastapi`, ni `sqlalchemy`, ni un SDK de fournisseur, ni `evaldojo.adapters` ; `evaldojo.app` n’importe aucun adaptateur. Contrôle par `ruff` (`TID251`, clé `lint.flake8-tidy-imports.banned-api`) et par un test d’arbre d’imports. Un test sur `uv.lock` refuse `langsmith`, `kiln-ai`, `ragas`, `deepeval`, `promptfoo`, `inspect-ai`, `langfuse` et `litellm`.

### AD-2 — Une seule passerelle vers les LLM

- **Binds:** CAP-2, CAP-7, CAP-11, CAP-12, CAP-13, CAP-14
- **Prevents:** un appel qui échappe au journal, au plafond ou au contrôle du rôle.
- **Rule:** seul `evaldojo.adapters.llm` importe `anthropic`, `openai` ou `google.genai`. Tout appel passe par `app.llm_gateway.LLMGateway.call(request, run_id)`, qui, dans l’ordre : résout le modèle (AD-3), vérifie que le modèle est admis au rôle du `run` (AD-4), applique le plafond et écrit la ligne `pending` (AD-4, AD-5), appelle l’adaptateur, clôt la ligne. Aucun autre code ne détient d’instance de `LLMClient`.

### AD-3 — Registre des modèles

- **Binds:** CAP-2, CAP-7, CAP-12, CAP-13, CAP-14
- **Prevents:** un modèle non daté au correcteur, un prix codé en dur, un juge par défaut, une entrée en rôle B ou C sans décision.
- **Rule:** `config/models.yaml` (versionné) décrit chaque modèle : `model_id` daté, `family`, `adapter` (`anthropic` | `openai_compatible` | `gemini`), `key_env` (absent pour un modèle local), `base_url_env`, prix d’entrée et de sortie par Mtok (`0` explicite en local), `supports_structured_output`, `token_counting` (`exact` | `upper_bound`), `roles` admis (`B`, `C`, `D`), `status` (`candidate` | `active` | `retired`), `decision_ref` (date et motif, obligatoire pour tout rôle B ou C), `calibration` (liste d’entrées `task`, source, date, TPR, TNR, AUC) et `judge_aliases` (identifiants de juge du banc qui désignent ce modèle). Le chargement échoue si un modèle admis au rôle C a un identifiant non daté ou contenant `preview`. Un modèle `retired` sort des rôles B, C et D ; ses verdicts restent au rôle A. Aucun modèle n’est désigné par défaut pour le rôle B.

### AD-4 — Lancements, rôles et plafond

- **Binds:** CAP-12, CAP-7, CAP-2, CAP-13, CAP-14
- **Prevents:** un appel sans plafond, un statut de lancement inventé par chaque story, deux appels concurrents qui dépassent ensemble le budget.
- **Rule:** tout appel porte un `run_id` non nul. Un `run` a un `kind` ∈ {`exercise`, `grading`, `interview`, `validation`} qui fixe son rôle (B, C, D, C) et un `budget_usd` (valeur par défaut par `kind` dans `Settings`). `run.status` suit le graphe fermé `created → running → done | cancelled | stopped_budget | failed`, écrit seulement par `RunRepository.transition()` ; seule la passerelle écrit `stopped_budget` et `failed`. Le contrôle du plafond et l’écriture `pending` se font dans une même transaction qui verrouille la base (`BEGIN IMMEDIATE`). `dépensé` = coût des appels `ok` + pire cas des appels `pending` ou `orphaned`. Pire cas (`domain.cost.worst_case`) = tokens d’entrée × prix d’entrée + `max_tokens` × prix de sortie ; si l’adaptateur n’a pas de comptage exact, les tokens d’entrée valent le nombre d’octets UTF-8 de la requête. Si `dépensé + pire_cas > budget_usd`, l’appel n’est pas émis et le `run` passe à `stopped_budget`. Un modèle sans prix est refusé.

### AD-5 — Journal des appels et hash

- **Binds:** CAP-12, CAP-5, CAP-7, CAP-14
- **Prevents:** un appel payé sans trace, deux façons de hacher, un hash qui change selon le système.
- **Rule:** la table `llm_call` est en ajout seul ; la ligne `pending` est committée dans sa propre transaction avant l’appel, sa clôture (`ok` | `error` | `refused`) dans une autre. Au démarrage, une ligne `pending` plus ancienne que le délai d’appel devient `error` avec `error_kind = orphaned`. Elle porte fournisseur, `model_id`, version renvoyée, `prompt_hash`, requête et réponse complètes, tokens, coût, `run_id`, rôle, tentative, horodatages. Les textes sont rendus par la seule fonction `domain.prompts.render(template, variables)`, puis normalisés en NFC et fins de ligne LF. `params` est un jeu fermé (`temperature`, `max_tokens`, `top_p`, `seed`, `response_schema`) entièrement renseigné avant le hash ; l’adaptateur n’envoie aucun paramètre absent du hash. `domain.hashing.sha256_canonical(obj)` = `"sha256:" + sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))`. `llm_call.prompt_hash` hache `{system, messages, params}` ; l’`instrument_prompt_hash` d’AD-7 hache `{system, template, params}`, le gabarit avant insertion des champs d’item. Un hash importé est une chaîne opaque, jamais recalculée. `content/` est en `eol=lf` (`.gitattributes`).

### AD-6 — Propriétaire unique des données de mesure

- **Binds:** CAP-4, CAP-5, CAP-7, CAP-8, CAP-9, CAP-10
- **Prevents:** deux modules qui créent les mêmes items ou écrivent des verdicts sous des formes différentes ; un verdict du rôle A produit en direct ; deux références humaines concurrentes.
- **Rule:** seul `app.ingest` écrit `dataset`, `item`, `verdict`, `label`, `annotation`, `annotator`, `calibration_report` et `import_batch`. Le chargeur de contenu remet ses items à `ingest.register_items()` (idempotent). Le rôle A ne reçoit que les origines `bench_import` et `public_pack`. `app.judge_exercise` remet ses verdicts à `ingest.record_learner_verdicts()` avec `origin = learner_run`, rôle B, `run_id` et le `llm_call_id` fourni par la passerelle. `label` est la référence mono-annotateur d’une campagne (`qb.label/1`) ; `annotation` est le registre multi-annotateurs (`ed.annotation/1`). Une métrique d’accord entre humains lit `annotation` ; une métrique juge contre référence lit `label` si le jeu n’a qu’un annotateur, sinon le consensus calculé par `domain.metrics.consensus`. Un même auteur ne peut étiqueter un item dans les deux tables avec deux valeurs différentes : l’import refuse l’incohérence.

### AD-7 — Clé d’instrument et séries

- **Binds:** CAP-4, CAP-5, CAP-10, CAP-14
- **Prevents:** une série qui mélange deux juges, deux prompts, deux harnais ou deux grilles ; deux versions d’une campagne comptées ensemble.
- **Rule:** la clé d’instrument d’un verdict est `(model_id, instrument_prompt_hash, rubric_version)`, `params` compris dans le hash (le harnais fait partie de l’instrument). Une série, une moyenne ou une comparaison dans le temps ne regroupe que des verdicts de même clé ; un verdict dont l’un des trois champs est `NULL` n’entre dans aucune série, seulement dans les calculs ponctuels de son lot. Pour une campagne importée à plusieurs `bench_commit`, les calculs lisent un seul commit, le plus récent importé, et l’écran le nomme.

### AD-8 — Champ absent : NULL, jamais deviné

- **Binds:** CAP-5, CAP-8
- **Prevents:** une visionneuse qui invente ou laisse vide un champ non fourni.
- **Rule:** un champ que la source ne fournit pas est stocké `NULL` (jamais `""`, `0` ni une valeur tirée d’un autre fichier). Le composant `absent.html` rend tout `NULL` d’un verdict ou d’une fiche d’instrument par « absent ». L’importeur ne lit que les fichiers du contrat d’import.

### AD-9 — Import à schéma fermé

- **Binds:** CAP-8, CAP-9, CAP-10
- **Prevents:** un import qui devine un format, accepte une ligne invalide en silence, crée un doublon ou s’arrête dans un état intermédiaire.
- **Rule:**
  - Chaque fichier est reconnu par un identifiant de schéma connu (`qb.manifest/1`, `qb.label/1`, `qb.judgment/1`, le rapport de calibration à sa version, `ed.annotation/1`, `ed.verdict/1`) et validé par un modèle Pydantic strict ; un schéma inconnu refuse le fichier. Aucun code propre au banc hors des analyseurs de ces schémas.
  - Un fichier = un `import_batch` = une transaction, écrite avec son rapport (acceptées, refusées, motifs) et un état `committed` ou `failed`. Une ligne invalide est refusée avec son motif, les autres passent.
  - Doublons : colonne `dedup_key` `UNIQUE` = `sha256` de `dataset_id | item_key | juge ou annotateur | coalesce(rubric_version, '∅') | bench_commit ou pack_id | replay_index`. Jamais de contrainte d’unicité sur des colonnes NULLables.
  - Une campagne s’importe une fois par `(campaign_id, bench_commit, schema_id)` pour les lots `committed` ; un nouveau `bench_commit` crée de nouveaux lots sans toucher aux anciens. Si le dossier source est un dépôt git, `git rev-parse HEAD` doit égaler `bench_commit`. `import --retry <batch_id>` rejoue un fichier corrigé sans dupliquer. Une campagne est « complète » quand ses trois éléments sont `committed`.
  - Un paquet s’importe une fois par `(pack_id, pack_sha256)` ; un autre `sha256` pour le même `pack_id` exige `--replace`, seul cas de suppression de lignes.
  - Les valeurs sont normalisées par la table de correspondance testée de chaque analyseur (AD-21) ; une valeur hors table refuse la ligne.
  - L’import signale, sans refuser, les écarts au protocole : moins de 30 positifs ou 30 négatifs, moins de 3 annotateurs, moins de 3 rejeux.
  - Annotations en CSV UTF-8 ou XLSX, mêmes colonnes ; `annotator_id` est un pseudonyme ; l’obligation de `critique` est une règle de module, pas du schéma `ed.annotation/1`.

### AD-10 — Deux stockages, deux régimes

- **Binds:** all
- **Prevents:** du contenu modifié en base sans relecture ; de l’état d’apprenant écrit dans des fichiers ; un jeu sans licence.
- **Rule:** le contenu (exposés, items, corrigés, grilles, gabarits de prompts, cas d’entretien, cartes d’outils) et les paquets précalculés sont des fichiers versionnés sous `content/` et `packs/`, lus seuls. L’état vit dans la base via SQLAlchemy 2, schéma géré par Alembic, URL fournie par `Settings` (SQLite en local). Les paquets publics entrent par `app.ingest` au format `ed.verdict/1` ; leur manifeste porte `license` et `attribution`, sans quoi le paquet est refusé ; tout écran qui montre des données d’un paquet affiche son attribution.

### AD-11 — Contenu relu, typé et scellé

- **Binds:** CAP-1, CAP-2, CAP-3, CAP-6, CAP-13
- **Prevents:** un item rédigé par Claude qui entre sans relecture d’Anaël, ou modifié après sa relecture.
- **Rule:** chaque fichier de contenu porte `kind`, `content_version`, `reviewed: true` et `reviewed_on`, et il est validé par le modèle Pydantic de son `kind` (`item`, `lesson`, `rubric`, `prompt_template`, `interview_case` avec `prepared_by_family`, `tool_card` avec `surveyed_on`). `content/.reviewed.lock` consigne le `sha256` de chaque fichier relu ; le chargeur ignore et signale tout fichier sans ces champs ou dont le `sha256` diffère du verrou. Toute réponse enregistrée porte la `content_version` de l’item.

### AD-12 — Notation par panel, rondes et règles versionnées

- **Binds:** CAP-1, CAP-2, CAP-3, CAP-13, CAP-14
- **Prevents:** deux sources de vérité pour un classement ; un panel d’une seule famille ; un ancien résultat recalculé avec de nouveaux seuils ; une contestation sans trace.
- **Rule:**
  - Une note est une ligne `grade` (tentative ou entretien, `grading_round`, `grader_kind` `llm` | `human`, `model_id`, note 0–2, justification, `llm_call_id`, `rubric_version`, `grading_rules_version`).
  - Le panel est choisi par `domain.pedagogy.select_panel()`, qui refuse deux modèles de même `family`. Une ronde est complète avec une note par membre ; une ronde incomplète vaut « en attente de notation ».
  - Une contestation est une ligne `grade_contest` en ajout seul. `app.grading.regrade()`, seul chemin d’écriture, ouvre une nouvelle ronde LLM ou enregistre une note humaine d’Anaël ; une note humaine prime dans sa ronde.
  - Classement (maîtrisé, fragile, lacune, idée fausse), réussite (deux notes ≥ 1,5), « non tranché » (écart ≥ 1) sont des fonctions de `domain.pedagogy` appliquées à la lecture sur la dernière ronde complète, jamais stockées. Aucune fonction n’agrège un score total.
  - Seuils de note et de confiance dans `config/grading.yaml`, liste de versions en ajout seul ; chaque ligne lue est évaluée avec sa `grading_rules_version`. Une version porte `provisional: true` tant que CAP-14 n’a pas validé le correcteur ; la sortie du provisoire est une nouvelle version, commitée avec la mise à jour de `models.yaml:calibration`.

### AD-13 — Mode sans clé

- **Binds:** CAP-11, CAP-7, CAP-2
- **Prevents:** une page qui appelle un LLM à l’affichage ou qui échoue sans clé.
- **Rule:** au démarrage, un modèle est disponible si sa `key_env` (quand elle est déclarée) et sa `base_url_env` (quand elle est déclarée) sont présentes. La joignabilité d’un modèle local se teste à la sélection, jamais au `GET` ; un échec lève `ProviderUnavailable`. Aucun appel de LLM n’est déclenché par un `GET`. Une fonction en direct (CAP-7, notation, entretien, validation du correcteur) vérifie `gateway.available(role)` et rend sinon l’écran « indisponible sans clé ». Une réponse libre sans notation possible est enregistrée et marquée « en attente de notation ».

### AD-14 — Métriques pures et valeurs de référence testées

- **Binds:** CAP-4, CAP-9, CAP-10, CAP-14
- **Prevents:** deux implémentations d’un indicateur ; une valeur attendue d’exercice qui diverge du calcul ; une dépendance de licence incompatible.
- **Rule:** chaque indicateur (accord brut, τ-b de Kendall, κ de Cohen, π de Scott, TPR, TNR, Wilson, Newcombe, α de Krippendorff nominal et ordinal, alt-test, biais de position et de longueur pour les verdicts `pairwise`, bruit de test-retest) a une seule fonction dans `domain.metrics`, écrite dans le projet. Le paquet `krippendorff` (GPLv3 déclaré) ne sert que d’oracle dans les tests. Sous 30 positifs ou 30 négatifs, une métrique de juge renvoie un avertissement de puissance. Les valeurs attendues des exercices sont produites par ces fonctions et figées dans `packs/` ; des tests vérifient : 88 % d’accord et κ nul pour le juge « toujours vrai », Wilson 12/12 ≈ 76 %, Newcombe ≈ −2 à +16 points pour l’écart de Gemini Decision 2, τ-b = φ sur étiquettes binaires, MT-Bench à 63 % et 81 %.

### AD-15 — Écart toujours accompagné de son bruit

- **Binds:** CAP-10, CAP-4
- **Prevents:** un écart affiché nu, interprété sous le bruit, ou un bruit inventé.
- **Rule:** une comparaison est un objet `domain.metrics.Delta(value, ci_low, ci_high, noise)`. `noise` ne vient que de `domain.metrics.test_retest_noise(replays)`, qui exige au moins 3 rejeux de la même clé d’instrument et renvoie `None` sinon. Les gabarits n’affichent un écart qu’à travers `delta.html`, qui montre le bruit et remplace toute conclusion par « non interprétable » si `|value| < noise` ou si `noise` est `None`.

### AD-16 — Couture vers l’hébergé

- **Binds:** all
- **Prevents:** une réécriture au passage à l’hébergé (identité, chemins, configuration, base).
- **Rule:** l’identité passe par le port `Identity` (adaptateur `LocalSingleUser`) ; toute ligne d’état porte `learner_id`. La configuration passe par `pydantic-settings` (`.env` non versionné en local) ; aucun chemin absolu ni propre à Windows dans le code. Le serveur écoute `127.0.0.1` par défaut et démarre par `uv run evaldojo serve`.

### AD-17 — Note de décision hors de portée des LLM

- **Binds:** CAP-13
- **Prevents:** un chiffre ou un brouillon suggéré par un modèle ; une note qui ne suit pas la forme imposée.
- **Rule:** `app.decision_note` n’importe pas `app.llm_gateway` (test d’arbre d’imports) et la passerelle refuse toute requête au contexte `decision_note`. La note suit le schéma `decision_note/1`, qui vérifie la présence d’un seuil par type d’erreur jugé sur la borne basse, d’un test d’écart entre groupes, d’une stabilité mesurée et du traitement de chaque fait du pilote, sans proposer de valeur. `config/bench_thresholds.yaml` porte les seuils du 2026-10-25 avec `in_force_since` et `superseded_by` ; ils s’affichent « en vigueur » jusqu’au dépôt de la note.

### AD-18 — Preuves figées et exportables

- **Binds:** CAP-3, CAP-13, CAP-14
- **Prevents:** des preuves qui changent quand une règle évolue, ou écrites deux fois.
- **Rule:** une preuve (passation, validation du module, entretien et ses notes, note de décision, validation du correcteur) est écrite seulement par `app.evidence.freeze(kind, subject_id)`, depuis une action `POST` explicite, jamais un `GET`. C’est un instantané JSON immuable (`content_version`, `grading_rules_version`, `sha256`), unique par `(learner_id, kind, subject_id)` ; un second appel renvoie l’existant. L’export produit un dossier Markdown + JSON à partir de ces seuls instantanés.

### AD-19 — Identité d’un item

- **Binds:** CAP-4, CAP-5, CAP-8, CAP-9, CAP-10, CAP-14
- **Prevents:** des étiquettes, annotations et verdicts du même critère rangés sous des clés différentes, qui ne se rejoignent plus.
- **Rule:** un item est `(dataset_id, item_key)`. `item_key` est la valeur brute de `key` (`qb.label/1`, `qb.judgment/1`) ou de `item_id` (`ed.annotation/1`, `ed.verdict/1`), sans transformation. `dataset_id` = `campaign_id` pour le banc, `pack_id` pour un paquet, `content:<module>` pour le contenu ; pour une annotation, il est fourni par l’option obligatoire `--dataset` de `import`, jamais déduit. Un enregistrement dont l’item n’existe pas est refusé, sauf dans le lot qui crée ses propres items (banc, paquet). Un test de contrat vérifie, sur un échantillon du banc, que chaque `key` de `qb.judgment/1` retrouve une `key` de `qb.label/1`.

### AD-20 — Fiche d’instrument : vue calculée à deux sources

- **Binds:** CAP-5, CAP-7, CAP-14
- **Prevents:** deux propriétaires de la fiche, une calibration du banc présentée comme celle du correcteur, un lancement sans fiche vue.
- **Rule:** la fiche est calculée par `domain.instruments.card()`, jamais stockée, en deux blocs étiquetés par leur source : « Verdict » (champs de la ligne, `NULL` → « absent ») et « Registre » (`models.yaml`, joint par `judge_aliases` ; sans entrée : « hors registre »). La calibration importée vit dans `calibration_report` et n’écrase jamais `models.yaml`. Le bloc « Registre » d’un rôle n’affiche que les calibrations dont `task` correspond à ce rôle (`corrector` pour C), sinon « non mesuré ». `judge_exercise.launch` exige le jeton du formulaire de confirmation affiché avec la fiche. Le passage d’un modèle à `active` au rôle C exige un lot de verdicts appariés ancien et nouveau correcteur sur les mêmes items.

### AD-21 — Forme d’un verdict

- **Binds:** CAP-4, CAP-5, CAP-7, CAP-8, CAP-10
- **Prevents:** des verdicts banc, paquet et exercice aux colonnes ou valeurs incompatibles ; des rejeux refusés comme doublons.
- **Rule:** la table `verdict` a pour colonnes : `id`, `dataset_id`, `item_key`, `origin`, `role`, `judge_id`, `model_id`, `provider`, `judged_at`, `instrument_prompt_hash`, `rubric_version`, `prompt_text`, `output_text`, `rationale`, `judgment_type` (`binary` | `pairwise` | `ordinal`), `value`, `raw_value`, `generator_family`, `campaign_id`, `bench_commit`, `pack_id`, `replay_group`, `replay_index`, `run_id`, `llm_call_id`, `import_batch_id`, `dedup_key`. `value` vaut `true` | `false` | `undecidable` | `invalid` en `binary`, `A` | `B` | `tie` | `invalid` en `pairwise`, un entier signé en `ordinal` ; `raw_value` garde la valeur source. Un juge `<id>-replay` du banc est rangé sous le `judge_id` de base avec `replay_group` = l’identifiant de rejeu et `replay_index` ≥ 1 (0 pour l’original). Une sortie illisible d’un juge d’exercice vaut `invalid`, jamais une nouvelle tentative silencieuse. Toute nouvelle colonne passe par une migration et une mise à jour de cet AD.

### AD-22 — Contrat du port LLM et exécution des lancements

- **Binds:** CAP-2, CAP-7, CAP-12, CAP-13, CAP-14
- **Prevents:** trois adaptateurs aux comportements différents ; un lancement long qui bloque une requête web ou se perd au redémarrage.
- **Rule:** `LLMClient` est synchrone : `complete(LLMRequest) -> LLMResponse` et `count_input_tokens(LLMRequest) -> int | None`. `LLMRequest` porte `model_id`, `system`, `messages`, `params` (AD-5) ; `LLMResponse` porte texte, objet structuré éventuel, tokens d’entrée et de sortie, version renvoyée, motif d’arrêt. L’adaptateur traduit `response_schema` vers la sortie structurée native, ne fait aucune reprise et lève `ProviderUnavailable` ou `ProviderError`. La passerelle reprend une erreur transitoire au plus `Settings.llm_max_attempts` fois, chaque tentative étant sa propre ligne `llm_call`. Une suite de tests de conformité commune s’applique aux trois adaptateurs et au `FakeLLMClient`. Un `run` multi-appels s’exécute dans `app.runner`, un fil d’arrière-plan unique du processus ; l’interface suit sa progression par htmx. Au démarrage, un `run` resté `running` passe à `failed` (`interrupted`) ; la reprise crée un nouveau `run` qui traite les seuls items sans verdict.

### AD-23 — Exploitation locale

- **Binds:** all
- **Prevents:** la perte des preuves avec le fichier de base ; deux têtes de migration ; une base à moitié migrée.
- **Rule:** base, journaux, sauvegardes et exports vivent sous `EVALDOJO_DATA_DIR`. SQLite en mode WAL. `evaldojo migrate` est la seule voie de migration et fait une sauvegarde avant ; `evaldojo serve` refuse de démarrer si la base n’est pas à la tête Alembic. `evaldojo backup` copie la base par l’API de sauvegarde SQLite. Une seule tête Alembic, vérifiée en CI avec la montée depuis une base vide. La CI (GitHub Actions, Windows, Linux, macOS) passe `ruff`, `pytest`, les tests d’arbre d’imports et de lockfile. Route `/health` ; le démarrage journalise les modèles disponibles, jamais les clés.

### AD-24 — Déroulé pédagogique

- **Binds:** CAP-1, CAP-2, CAP-3
- **Prevents:** des options montrées avant la réponse libre ; un corrigé montré pendant une passation ; un aiguillage recodé par écran.
- **Rule:** une passation (`placement_session`) stocke l’auto-évaluation par thème et l’ordre des items servis ; l’item suivant est donné par la fonction pure `domain.pedagogy.adaptive.next_item(state)`, seule source de l’aiguillage. Pour un item M ou D, le serveur ne rend les options qu’après avoir enregistré la réponse libre de la tentative. Aucun corrigé ni classement n’est rendu avant la clôture de la passation. « Je ne sais pas » est stocké `choice = NULL, dont_know = true`, jamais une option par défaut.

### AD-25 — Protocole de validation du correcteur

- **Binds:** CAP-14, CAP-2
- **Prevents:** des calculs avant la déclaration ; un jeu de test réutilisé pour régler la grille.
- **Rule:** `app.corrector_validation` exige une `validation_protocol` immuable (unité, étiquettes admises, traitement des invalides et des indécidables, règle de décision), horodatée avant tout calcul. Le jeu d’essai est partitionné `dev` et `test` à la création ; `test` n’est évalué qu’une fois par `rubric_version`, et une seconde évaluation est refusée. Le résultat met à jour la fiche du correcteur par une nouvelle version de `grading.yaml` et de `models.yaml:calibration` (AD-12).

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| Langue | Code, identifiants, tables et colonnes en anglais ; interface et contenus en français. |
| Identifiants | `uuid.uuid7()` (bibliothèque standard 3.14) pour toute ligne créée par l’application ; identifiants importés gardés tels quels (AD-19). |
| Dates | ISO 8601 UTC en base ; affichage en `Europe/Paris`. |
| Argent | USD en `Decimal`, 6 décimales. |
| Erreurs | Exceptions typées du domaine (`ImportRejected`, `UnknownSchema`, `BudgetExceeded`, `ProviderUnavailable`, `ProviderError`, `InvalidTransition`) ; le web les traduit en message français, jamais de trace brute à l’écran. |
| Journalisation | `logging` en JSON par ligne sous `EVALDOJO_DATA_DIR/logs` ; jamais de clé ni de prompt dans les journaux (le prompt va dans `llm_call`). |
| Configuration | `Settings` unique (`pydantic-settings`), variables préfixées `EVALDOJO_` ; les clés de fournisseur gardent leur nom habituel, déclaré par `key_env` dans `models.yaml`. |
| Confidentialité | Aucune donnée d’identité de l’apprenant ni des annotateurs dans une requête LLM ; annotateurs en pseudonymes ; un avertissement s’affiche au premier envoi d’une réponse libre à un fournisseur. |
| Écritures | Toute écriture d’état passe par un `POST` ; un `GET` n’écrit rien. |
| Interface | Pages rendues serveur, fragments htmx ; aucun script tiers depuis un CDN (htmx vendorisé sous `web/static/`). |
| Tests | `pytest` ; aucun fournisseur réel (`FakeLLMClient`) ; base SQLite temporaire par test ; ciblés pendant une story, suite complète avant intégration. |

## Stack

| Name | Version |
| --- | --- |
| CPython | 3.14.8 |
| uv | 0.12.23 |
| FastAPI | 0.168.3 |
| Uvicorn | 0.58.0 |
| Jinja2 | 3.1.6 |
| htmx (vendorisé) | 2.0.11 |
| python-multipart | 0.0.37 |
| SQLAlchemy | 2.1.10 |
| Alembic | 1.20.1 |
| SQLite (embarqué dans CPython 3.14.8) | 3.53.1 |
| Pydantic | 2.14.4 |
| pydantic-settings | 2.16.4 |
| anthropic | 2.23.0 |
| openai | 3.74.1 |
| google-genai | 3.12.0 |
| httpx | 0.29.0 |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| statsmodels | 0.15.0 |
| openpyxl | 3.1.5 |
| pytest | 9.2.0 |
| ruff | 0.17.8 |
| krippendorff (test seulement, oracle) | 0.9.0 |

## Structural Seed

### Contexte et déploiement (lot 1, local)

```mermaid
flowchart LR
  user((Anaël)) -->|navigateur| web
  subgraph pc[PC local]
    web[evaldojo serve<br/>FastAPI 127.0.0.1] --> runner[app.runner<br/>fil d'arrière-plan]
    web --> data[(EVALDOJO_DATA_DIR<br/>SQLite WAL · logs · backups · exports)]
    web --> files[content/ · packs/ · config/]
    cli[evaldojo import · migrate · backup] --> data
    cli --> bench[dossier slm-quality-bench<br/>au commit désigné]
    cli --> sheet[annotations CSV / XLSX]
    runner --> local_llm[llama-server · Ollama<br/>localhost]
  end
  runner -->|HTTPS, clé .env| anth[Anthropic]
  runner -->|HTTPS| oai[compatibles OpenAI<br/>OpenAI · Azure · MiMo · Mistral]
  runner -->|HTTPS| gem[Gemini]
```

### Modèle de données (entités et relations)

```mermaid
erDiagram
  LEARNER ||--o{ ATTEMPT : fait
  LEARNER ||--o{ PLACEMENT_SESSION : passe
  PLACEMENT_SESSION ||--o{ ATTEMPT : contient
  ATTEMPT ||--o{ GRADE : "reçoit (rôle C)"
  GRADE ||--o{ GRADE_CONTEST : "contestée par"
  LEARNER ||--o{ RUN : lance
  RUN ||--o{ LLM_CALL : journalise
  GRADE }o--o| LLM_CALL : "produite par"
  DATASET ||--o{ ITEM : contient
  IMPORT_BATCH ||--o{ VERDICT : apporte
  IMPORT_BATCH ||--o{ LABEL : apporte
  IMPORT_BATCH ||--o{ ANNOTATION : apporte
  IMPORT_BATCH ||--o{ CALIBRATION_REPORT : apporte
  ITEM ||--o{ VERDICT : "jugé par"
  ITEM ||--o{ LABEL : "étiqueté par"
  ITEM ||--o{ ANNOTATION : "annoté par"
  ANNOTATOR ||--o{ ANNOTATION : écrit
  RUN ||--o{ VERDICT : "learner_run (rôle B)"
  VERDICT }o--o| LLM_CALL : "produit par"
  LEARNER ||--o{ INTERVIEW : passe
  INTERVIEW ||--o{ GRADE : "notée (rôle C)"
  LEARNER ||--o{ VALIDATION_PROTOCOL : déclare
  LEARNER ||--o{ EVIDENCE : "fige"
  LEARNER ||--o{ DECISION_NOTE : dépose
```

### Arborescence de départ

```text
eval-dojo/
  pyproject.toml            # uv, ruff (TID251), pytest
  .gitattributes            # content/ en eol=lf
  config/
    models.yaml             # registre des modèles (AD-3)
    grading.yaml            # versions des seuils du correcteur (AD-12)
    bench_thresholds.yaml   # seuils du banc en vigueur (AD-17)
  content/module-1/         # contenu relu et typé (AD-10, AD-11) + .reviewed.lock
  packs/                    # paquets ed.verdict/1 + manifeste (licence, attribution, sha256), valeurs attendues
  src/evaldojo/
    domain/                 # metrics/, pedagogy/, instruments.py, prompts.py, hashing.py, cost.py
    ports/                  # Protocols
    app/                    # cas d'usage, llm_gateway.py, runner.py, ingest.py, evidence.py
    adapters/
      llm/                  # anthropic.py, openai_compatible.py, gemini.py, fake.py
      db/                   # modèles SQLAlchemy, dépôts
      ingest/               # analyseurs qb.*, ed.annotation/1, ed.verdict/1
      content/              # chargeur et modèles Pydantic par kind
      identity/             # local_single_user.py
    web/                    # routes, templates/ (absent.html, delta.html), static/htmx.min.js
    cli.py                  # serve | migrate | backup | import | pack
  migrations/               # Alembic, une seule tête
  tests/                    # dont conformité des adaptateurs, arbre d'imports, lockfile, valeurs de référence
```

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| CAP-1 Étage Comprendre | `app.lessons`, `domain.pedagogy`, `content/` | AD-10, AD-11, AD-12, AD-24 |
| CAP-2 Étage Juger | `app.grading`, `domain.pedagogy` | AD-2, AD-4, AD-12, AD-13, AD-24 |
| CAP-3 Positionnement adaptatif | `app.placement`, `domain.pedagogy.adaptive` | AD-11, AD-12, AD-18, AD-24 |
| CAP-4 Métriques du marché | `domain.metrics`, `packs/` | AD-6, AD-7, AD-14, AD-15, AD-21 |
| CAP-5 Visionneuse de verdict | `web`, `domain.instruments` | AD-7, AD-8, AD-20, AD-21 |
| CAP-6 Carte d’outils | `content/module-1/`, `app.lessons` | AD-10, AD-11 |
| CAP-7 Juge d’exercice | `app.judge_exercise`, `app.runner` → `app.ingest` | AD-2, AD-3, AD-4, AD-6, AD-13, AD-20, AD-22 |
| CAP-8 Import banc et annotations | `cli import`, `app.ingest`, `adapters.ingest` | AD-6, AD-8, AD-9, AD-19, AD-21 |
| CAP-9 Référence humaine | `domain.metrics` sur `label` et `annotation` | AD-6, AD-14, AD-19 |
| CAP-10 Stabilité | `domain.metrics` sur les rejeux importés | AD-7, AD-14, AD-15, AD-21 |
| CAP-11 Mode sans clé | `app.llm_gateway`, `web` | AD-10, AD-13 |
| CAP-12 Journal et plafond | `app.llm_gateway`, table `llm_call` | AD-2, AD-4, AD-5, AD-22 |
| CAP-13 Fin de module | `app.interview`, `app.grading`, `app.decision_note`, `app.evidence` | AD-11, AD-12, AD-17, AD-18 |
| CAP-14 Validation du correcteur | `app.corrector_validation`, `domain.metrics` | AD-3, AD-12, AD-14, AD-18, AD-20, AD-25 |
| Exploitation | `cli`, `adapters.db`, CI | AD-23, AD-16 |

## Deferred

- **Étape hébergée** (conteneur, Postgres, identité externe OIDC, résidence des données, clés côté serveur, file de tâches hors processus à la place d’`app.runner`) : hors lot 1 ; AD-16 et AD-22 gardent la couture. À décider quand l’hébergement sera planifié.
- **Export JSONL/YAML vers LangSmith, Kiln, promptfoo** : réservé à l’étape hébergée (non-objectif du lot 1).
- **Écran d’annotation (open coding)** : module 2 ; il écrira dans `annotation` par `app.ingest` (AD-6) et rendra la `critique` obligatoire par règle de module (AD-9).
- **Champs manquants côté banc** (relevé du 2026-12-20) : les verdicts `qb.judgment/1` n’ont ni prompt, ni justification, ni hash de prompt, ni version de grille, ni modèle daté ; `calibration-report.json` n’a ni TPR, ni TNR, ni π de Scott. CAP-5 affiche « absent » (AD-8) et ces verdicts n’entrent dans aucune série (AD-7) jusqu’à ce que le banc les produise ; à ajouter à la demande au banc. La leçon « le harnais fait partie de l’instrument » s’appuie d’ici là sur les paquets publics et les exercices.
- **Corrigés dans un dépôt public** : banque d’items et corrigés lisibles avant passation. À trancher avant d’ouvrir l’application à d’autres apprenants (dépôt de contenu privé ou paquet chiffré).
- **Paramètres réels de gpt-5.5** (`temperature`, `logprobs`) : un appel de test avant de figer le correcteur dans `models.yaml`.
- **Échelle d’accord de HelpSteer3** (α ordinal, signe seul ou les deux) : choix de contenu d’Anaël ; `judgment_type = ordinal` et `domain.metrics` couvrent les deux.
- **Flux (streaming) de l’entretien** : réponse complète par tour au lot 1 ; le flux attend un besoin mesuré.
- **Démarrage assisté des modèles locaux** (`llama-server`, Ollama) : hors application au lot 1 ; la joignabilité est testée à la sélection (AD-13).
