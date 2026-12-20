---
status: draft
stepsCompleted: [1, 2, 3, 4]
inputDocuments:
  - _bmad-output/specs/spec-eval-dojo-lot-1/SPEC.md
  - _bmad-output/specs/spec-eval-dojo-lot-1/donnees-et-formats.md
  - _bmad-output/specs/spec-eval-dojo-lot-1/protocole-validation-juge.md
  - _bmad-output/planning-artifacts/architecture/architecture-EvalDojo-2026-12-20/ARCHITECTURE-SPINE.md
context:
  - _bmad-output/planning-artifacts/architecture/architecture-EvalDojo-2026-12-20/reviews/
validation: "2026-12-20 : epic 10 validé (couverture, dépendances, critères) ; document en draft tant que les epics 1 à 9 et 11 à 14 ne sont pas découpés."
scope: "Lot 1. Exigences des 14 capacités ; seul l'epic 10 (CAP-10, stabilité) est découpé à ce jour (arbitrage d'Anaël du 2026-12-20)."
---

# EvalDojo - Epic Breakdown

## Overview

Ce document découpe le lot 1 d'EvalDojo (module 1 « Mesurer la mesure », en local) en epics et stories, d'après le SPEC du lot 1, ses compagnons et le socle d'architecture. Il n'y a pas de PRD : le SPEC en tient lieu. Il n'y a pas de document UX : l'affichage suit les règles du socle (AD-8, AD-15). Le numéro d'un epic reprend celui de sa capacité (epic N ↔ CAP-N).

## Requirements Inventory

### Functional Requirements

FR1: (CAP-1) Étage Comprendre : exposés, QCM à 3 options plus « Je ne sais pas », justification en une phrase, confiance de 1 à 3 ; chaque réponse est classée maîtrisée, fragile, lacune ou idée fausse ; profil par notion, sans score total.
FR2: (CAP-2) Étage Juger : réponse libre avant les options, puis choix justifié ; notée par le correcteur (rôle C) ; réussi si les deux correcteurs notent ≥ 1,5/2 ; écart ≥ 1 point → « non tranché », justifications montrées.
FR3: (CAP-3) Positionnement adaptatif repassable (deux étapes par thème), profil comparable à celui du 2026-10-20.
FR4: (CAP-4) Sur étiquettes précalculées : accord brut, τ-b de Kendall, κ / π de Scott, TPR et TNR avec Wilson ; l'apprenant explique l'écart (juge « toujours vrai » : 88 % et κ nul) ; existe aussi sur MT-Bench ; valeurs vérifiées par des tests.
FR5: (CAP-5) Visionneuse d'un verdict en lecture seule ; les 6 juges du pilote s'ouvrent ; un champ non fourni s'affiche « absent ».
FR6: (CAP-6) Carte « quel outil pour quel geste » du module 1 et son mini-exercice précalculé, corrigé sans clé.
FR7: (CAP-7) Juge d'exercice (rôle B) choisi sans défaut, fiche d'instrument affichée avant lancement, résultat versé aux calculs de CAP-4.
FR8: (CAP-8) Import des campagnes de `slm-quality-bench` (identifiant + commit, sans code propre au banc) et des annotations au format fixé ; ligne invalide refusée avec son motif.
FR9: (CAP-9) Qualification de la référence humaine : α de Krippendorff dès 2 annotateurs, plafond humain et alt-test dès 3 ; sur MT-Bench, HelpSteer3 FR (7 niveaux et signe) et le jeu français de 60 critères.
FR10: (CAP-10) Stabilité d'un juge par test-retest sur les rejeux du banc et écart minimal interprétable ; l'application refuse d'interpréter un écart inférieur au bruit mesuré et affiche ce bruit à côté de l'écart. Détail :
- FR10.1: Import des rejeux du banc. `<id>-replay` prend `replay_index = 1`, `<id>-replay-N` (N entier ≥ 2) prend `replay_index = N`, `replay_group = blocking.judge.id`, `judge_id` = identifiant de base. Ordre d'import : juge de base, puis rejeux par rang croissant, puis `labels.jsonl`, puis le rapport. Un rejeu n'est rangé sous le juge de base que si sa clé d'instrument égale celle de l'original au même `bench_commit` ; sinon juge à part (`replay_index = 0`, identifiant entier) et avertissement d'import. Un rang manquant ne bloque rien. `-replay-start`, `-replay-end` et tout autre suffixe ne sont pas des rejeux. `replay_index` entre dans `dedup_key`. (AD-9, AD-21)
- FR10.2: Isolement des rejeux : tout calcul ponctuel, toute série et toute comparaison ne lisent que `replay_index = 0` ; seul `test_retest_noise` lit les rejeux. (AD-7)
- FR10.3: `domain.metrics.test_retest_noise` : exige au moins 3 rejeux (`replay_index ≥ 1`) de la même clé d'instrument sur les mêmes items, renvoie `None` sinon ; définition du bruit fixée ci-dessous (« Additional Requirements », AR-N1).
- FR10.4: Un écart est un objet `domain.metrics.Delta(value, ci_low, ci_high, noise)` et ne s'affiche que par `delta.html`, qui montre le bruit à côté et remplace toute conclusion par « non interprétable » si `|value| < noise` ou si `noise` est `None`. (AD-15)
- FR10.5: `gemini-decision`, qui n'a qu'un rejeu, voit ses écarts affichés « non interprétable », avec la raison (bruit non mesuré : 1 rejeu sur 3 requis). L'epic 10 l'affiche sur la page de stabilité ; l'écart de biais de +6 points (Newcombe) relève de l'epic 4, qui l'affiche par `delta.html` et obtient « non interprétable » sans règle propre.
- FR10.6: Exercice de l'apprenant : il choisit la règle du bruit (moyenne, maximum ou part des unités instables) et la justifie, mesure lui-même le bruit d'`opus` sur les rejeux du pilote, en déduit l'écart minimal interprétable et explique par écrit pourquoi les 7 écarts entre `opus` et `opus-rationale` ne démontrent aucun effet du gabarit.
FR11: (CAP-11) Mode sans clé : Comprendre, Juger, CAP-4, 5, 6, 9 et 10 fonctionnent ; CAP-7 et la notation en direct sont indisponibles et l'écran le dit.
FR12: (CAP-12) Journal de chaque appel de LLM (fournisseur, modèle, version, hash du prompt, tokens, coût) ; arrêt avant l'appel qui dépasserait le plafond.
FR13: (CAP-13) Fin de module sur preuves : nouvelles questions, entretien de 10 minutes (rôle D, noté par C), note de décision ; validation selon les trois conditions ; preuves conservées et exportables.
FR14: (CAP-14) Validation du correcteur par le protocole de validation d'un juge ; met à jour sa fiche d'instrument ; seuils de CAP-2 « provisoires » jusque-là.

### NonFunctional Requirements

NFR1: Application locale, mono-utilisateur, sans authentification ; seuls les appels de LLM quittent le PC ; clés lues dans un `.env` non versionné.
NFR2: Agnostique du fournisseur (Anthropic, compatibles OpenAI, Gemini) ; passage à l'hébergé sans réécriture (AD-16).
NFR3: Le rôle A ne fait jamais d'appel en direct ; tout verdict porte modèle, date, hash du prompt et version de grille ; aucune tendance ne traverse un changement de juge (AD-7).
NFR4: Interface et contenus en français, code et identifiants en anglais.
NFR5: Métriques pures, une fonction par indicateur dans `domain.metrics`, valeurs de référence vérifiées par des tests (AD-14).
NFR6: Un champ non fourni est `NULL` et s'affiche « absent », jamais deviné (AD-8).
NFR7: Import à schéma fermé : un format inconnu est refusé, jamais deviné (AD-9).
NFR8: Rien n'entre dans l'application qu'Anaël n'ait relu ; Claude ne propose ni seuils du banc ni brouillon de note de décision (AD-17).

### Additional Requirements

Socle d'architecture (`ARCHITECTURE-SPINE.md`), règles qui gouvernent CAP-10 :
- AR-7 (AD-7) : clé d'instrument `(model_id, instrument_prompt_hash, rubric_version)` ; calculs sur `replay_index = 0` seulement ; une campagne importée à plusieurs commits est lue au dernier commit complet, nommé à l'écran.
- AR-9 (AD-9) : commande `import bench --campaign <c> --bench-commit <sha> --data <dossier> [--bench-repo <dépôt>]` ; `dedup_key` inclut `replay_index` ; ligne `judgment_manifest` par lot.
- AR-14 (AD-14) : bruit de test-retest = une fonction de `domain.metrics`, écrite dans le projet ; valeurs figées dans `packs/` et vérifiées par des tests.
- AR-15 (AD-15) : objet `Delta`, gabarit `web/templates/delta.html`, « non interprétable ».
- AR-21 (AD-21) : colonnes `replay_group`, `replay_index` de `verdict` ; correspondance unique dans `adapters.ingest` ; `instrument_prompt_hash` préfixé `qb:` dérivé du manifeste, `config_hash` exclu (il séparerait un juge de son rejeu).
- AR-STACK : CPython 3.14, uv, FastAPI + Jinja2 + htmx, SQLAlchemy 2.1 + Alembic, SQLite, pytest, ruff (versions épinglées dans le socle).

Définition du bruit, arbitrage d'Anaël du 2026-12-20 (complète AD-15, qui ne la fixait pas ; relectures A2-09 et adversaire-2 C1) :
- AR-N1 : un **passage** est l'ensemble des verdicts d'une clé d'instrument pour un `replay_index` donné, original compris (`replay_index = 0`). Le bruit se calcule sur l'original et tous ses rejeux présents, restreints aux items communs à tous les passages ; le minimum de 3 ne compte que les rejeux (`replay_index ≥ 1`).
- AR-N2 : le bruit est le **désaccord maximal entre deux passages** (option B, prudente et indépendante du nombre de rejeux), exprimé dans l'unité de l'écart comparé :
  - écart de désaccord entre deux juges (ex. `opus` contre `opus-rationale`) : maximum, sur les paires de passages, de la part de verdicts différents ;
  - écart d'une métrique (accord brut, TNR, écart de biais…) : maximum, sur les paires de passages, de la valeur absolue de la différence de cette métrique.
- AR-N3 : les verdicts `invalid` sont exclus des dénominateurs (AD-21) et leur nombre s'affiche à côté.
- AR-N5 : écart entre deux juges : bruit = le plus grand des deux bruits, `None` dès que l'un manque ; `delta.html` affiche chaque bruit connu et nomme le juge non mesuré (arbitrage d'Anaël du 2026-12-20, table ronde ; reporté dans AD-15).
- AR-N4 : valeur de référence sur le pilote (`pilot-20261017`, `opus` + 3 rejeux, 6 paires) : 9 à 12 verdicts différents sur 875, 9,8 en moyenne, 18 unités instables ; bruit de désaccord attendu = 12/875 ≈ 1,37 point. Les 7 écarts `opus` / `opus-rationale` (0,80 point) sont sous ce bruit : « non interprétable ».

### UX Design Requirements

Aucun document UX au lot 1. Exigences d'affichage tirées du socle :
- UX-DR1 : un écart s'affiche toujours avec sa valeur, son intervalle, son bruit et sa conclusion, par le seul gabarit `delta.html`.
- UX-DR2 : sous le bruit ou sans bruit mesuré, la conclusion est remplacée par « non interprétable », avec la raison (« écart inférieur au bruit » ou « bruit non mesuré : n rejeux sur 3 requis »).
- UX-DR3 : un champ absent s'affiche « absent » par `absent.html` (AD-8).

### FR Coverage Map

FR1: Epic 1 - Étage Comprendre
FR2: Epic 2 - Étage Juger
FR3: Epic 3 - Positionnement adaptatif
FR4: Epic 4 - Métriques du marché (dont l'écart de biais de `gemini-decision`, part de FR10.5)
FR5: Epic 5 - Visionneuse de verdict
FR6: Epic 6 - Carte d'outils
FR7: Epic 7 - Juge d'exercice
FR8: Epic 8 - Import du banc et des annotations
FR9: Epic 9 - Référence humaine
FR10.1: Epic 10 - Story 10.1
FR10.2: Epic 10 - Story 10.1
FR10.3: Epic 10 - Story 10.2
FR10.4: Epic 10 - Stories 10.3 et 10.4
FR10.5: Epic 10 - Story 10.4 (page de stabilité) ; Epic 4 (écart de biais)
FR10.6: Epic 10 - Story 10.5
FR11: Epic 11 - Mode sans clé (CAP-10 couvert par les critères des stories 10.4 et 10.5)
FR12: Epic 12 - Journal et plafond
FR13: Epic 13 - Fin de module
FR14: Epic 14 - Validation du correcteur
UX-DR1, UX-DR2: Epic 10 - Story 10.3
UX-DR3: Epic 5 (premier usage) ; réutilisé en 10.3

## Epic List

Le numéro d'un epic reprend celui de sa capacité. **Ordre de développement conseillé : 8 → 10 (stories 10.1 à 10.4) → 4**, la story 10.5 après l'epic 1 ; les autres epics sont à ordonner à leur découpage. Seul l'epic 10 est découpé à ce jour.

### Epic 1 : Étage Comprendre — *à découper*
L'apprenant suit exposés et QCM et obtient son profil par notion. **FRs :** FR1. Fournit le chargeur de contenu scellé (AD-11) et l'enregistrement des réponses, utilisés par la story 10.5.

### Epic 2 : Étage Juger — *à découper*
Réponse libre avant les options, notée par le correcteur. **FRs :** FR2.

### Epic 3 : Positionnement adaptatif — *à découper*
**FRs :** FR3.

### Epic 4 : Métriques du marché — *à découper*
L'apprenant calcule et explique accord brut, τ-b, κ / π, TPR, TNR et leurs intervalles. **FRs :** FR4, part de FR10.5. Réutilise `Delta`, `delta.html` et `domain.metrics.wilson` livrés par l'epic 10 ; l'écart de biais de `gemini-decision` (+6 points, Newcombe ≈ −2 à +16) passe par `delta.html` et s'affiche « non interprétable » (bruit non mesuré, 1 rejeu sur 3).

### Epic 5 : Visionneuse de verdict — *à découper*
**FRs :** FR5.

### Epic 6 : Carte d'outils — *à découper*
**FRs :** FR6.

### Epic 7 : Juge d'exercice — *à découper*
**FRs :** FR7.

### Epic 8 : Import du banc et des annotations — *à découper*
Une campagne du banc et un fichier d'annotations s'importent au format fixé. **FRs :** FR8. Pose le projet (AD-23), la table `verdict` complète d'AD-21 (colonnes `replay_group`, `replay_index` comprises), `judgment_manifest` et `import bench`. **Contrainte pour l'epic 10 :** l'epic 8 n'importe pas les dossiers `judgment-<id>-replay` et `judgment-<id>-replay-N` ; il les saute avec un avertissement « rejeu : pris en charge par CAP-10 ». Les suffixes `-replay-start`, `-replay-end` ne sont pas des rejeux et s'importent comme juges entiers.

### Epic 9 : Référence humaine — *à découper*
**FRs :** FR9.

### Epic 10 : Stabilité d'un juge
L'apprenant voit le bruit de test-retest de chaque juge du banc ; tout écart s'affiche à côté de son bruit et l'application refuse de conclure sous le bruit ou sans bruit mesuré. Un exercice lui fait mesurer le bruit d'`opus` et défendre pourquoi les 7 écarts `opus` / `opus-rationale` ne démontrent rien. **FRs :** FR10.1 à FR10.6. **Dépend de :** epic 8 (10.1 à 10.4), epic 1 (10.5).

### Epic 11 : Mode sans clé — *à découper*
**FRs :** FR11.

### Epic 12 : Journal et plafond des appels — *à découper*
**FRs :** FR12.

### Epic 13 : Fin de module sur preuves — *à découper*
**FRs :** FR13.

### Epic 14 : Validation du correcteur — *à découper*
**FRs :** FR14.

## Epic 10 : Stabilité d'un juge

L'apprenant mesure la stabilité d'un juge par test-retest sur les rejeux du banc et en déduit l'écart minimal interprétable ; l'application refuse d'interpréter un écart inférieur au bruit mesuré et affiche ce bruit à côté de l'écart (CAP-10). Gouverné par AD-7, AD-9, AD-14, AD-15 (définition du bruit du 2026-12-20) et AD-21. Les données du banc ne sont pas versionnées : chaque story teste sur des fixtures synthétiques dans `tests/`, et un test d'intégration sur le pilote réel (`$QUALITY_BENCH_DATA`, campagne `pilot-20261017`, commit `213ff2b`) est sauté quand la variable est absente.

### Story 10.1 : Importer les rejeux du banc au rang N

*FRs : FR10.1, FR10.2 · AD-7, AD-9, AD-21*

En tant qu'Anaël,
je veux que les rejeux d'une campagne du banc s'importent sous leur juge de base, à leur rang,
afin de mesurer la stabilité d'un juge sans que ses rejeux faussent les autres calculs.

**Acceptance Criteria:**

**Given** la campagne `pilot-20261017` au commit `213ff2b`, avec les dossiers `judgment-opus`, `judgment-opus-replay`, `judgment-opus-replay-2` et `judgment-opus-replay-3` aux manifestes égaux
**When** Anaël lance `import bench --campaign pilot-20261017 --bench-commit 213ff2b --data <dossier>`
**Then** les verdicts des quatre dossiers portent `judge_id = opus`, `replay_index` 0, 1, 2 et 3, et `replay_group` égal au `blocking.judge.id` de leur manifeste
**And** l'import traite le juge de base, puis ses rejeux par rang croissant, puis `labels.jsonl`, puis le rapport (AD-9)
**And** les dossiers de rejeu que l'epic 8 sautait sont désormais importés, et l'avertissement « rejeu : pris en charge par CAP-10 » disparaît

**Given** un rejeu dont la clé d'instrument `(model_id, instrument_prompt_hash, rubric_version)` diffère de celle de l'original importé au même `bench_commit`, ou dont l'original n'est pas importé à ce commit
**When** l'import le traite
**Then** il devient un juge à part (`judge_id` = identifiant entier, `replay_index = 0`) et l'import enregistre un avertissement qui nomme les deux clés

**Given** un dossier `judgment-x-replay-3` sans `judgment-x-replay-2`
**When** l'import le traite
**Then** il est importé au rang 3 sans erreur ni avertissement de rang

**Given** des dossiers `judgment-gemini-decision-replay-start`, `judgment-gemini-decision-replay-end` ou `judgment-x-replay-abc`
**When** l'import les traite
**Then** chaque juge garde son identifiant entier avec `replay_index = 0`

**Given** une campagne déjà importée avec ses rejeux
**When** la même commande est relancée
**Then** aucune ligne n'est ajoutée (`dedup_key` contient `replay_index`) et le compte rendu le dit

**Given** une base qui contient l'original et trois rejeux d'`opus` (4 × 875 verdicts)
**When** la fonction de dépôt `verdicts_for_metrics` est appelée pour `opus`
**Then** elle renvoie 875 verdicts, ceux de `replay_index = 0` (AD-7) ; c'est la fonction que tout calcul ponctuel, toute série et toute comparaison des epics suivants doivent appeler (point de revue)
**And** la fonction de dépôt `replay_passes` renvoie les 4 passages par `replay_index`, pour `test_retest_noise` seul

### Story 10.2 : Calculer le bruit de test-retest d'un juge

*FRs : FR10.3 · AD-14, AD-15 (AR-N1 à AR-N4)*

En tant qu'apprenant,
je veux une mesure unique du bruit d'un juge entre deux passages identiques,
afin de savoir quel écart est trop petit pour être interprété.

**Acceptance Criteria:**

**Given** `domain.metrics.test_retest_noise(passes, metric=None)`, où `passes` associe à chaque `replay_index` (0 compris) les verdicts d'une même clé d'instrument par `item_key`
**When** moins de 3 passages de rang ≥ 1 sont fournis
**Then** la fonction renvoie `None`

**Given** l'original et au moins 3 rejeux
**When** la fonction est appelée sans `metric`
**Then** elle renvoie un objet `Noise` dont `value` est le maximum, sur toutes les paires de passages, de la part de verdicts différents, calculée sur les items communs à tous les passages (AD-15)
**And** un item `invalid` dans un seul passage est exclu de toutes les paires, pour que chaque paire ait le même dénominateur
**And** `Noise` porte aussi `n_replays`, `n_items`, `n_pairs`, le nombre de verdicts différents par paire, la moyenne de ces nombres, le nombre d'unités qui changent au moins une fois et le nombre de verdicts `invalid` exclus des dénominateurs (AR-N3)

**Given** un `metric` (fonction des verdicts d'un passage vers un nombre, par exemple un accord brut)
**When** la fonction est appelée avec lui
**Then** `value` est le maximum, sur les paires de passages, de la valeur absolue de la différence de ce `metric`

**Given** des passages dont les clés d'instrument diffèrent
**When** la fonction est appelée
**Then** elle lève une erreur explicite, sans calculer

**Given** une fixture synthétique de 875 items et 4 passages dont les paires diffèrent de 9, 10, 10, 9, 9 et 12 verdicts, avec 18 unités instables
**When** le bruit est calculé
**Then** `value` = 12/875, la moyenne = 9,8 et les unités instables = 18 ; la valeur 12/875 est figée dans `packs/` comme valeur de référence (AD-14)
**And** le test d'intégration sur le pilote réel retrouve 12/875 pour `opus`, et `None` pour `gemini-decision` (1 rejeu)

**Given** le module `domain.metrics`
**When** les tests d'architecture tournent
**Then** `test_retest_noise` n'importe ni base de données ni web : c'est une fonction pure

### Story 10.3 : Afficher un écart à côté de son bruit

*FRs : FR10.4 · UX-DR1, UX-DR2, UX-DR3 · AD-8, AD-15 (AR-N5)*

En tant qu'apprenant,
je veux que tout écart s'affiche avec son intervalle, son bruit et une conclusion qui refuse de trancher sous le bruit,
afin de ne jamais lire comme un effet ce qui n'est que de l'instabilité.

**Acceptance Criteria:**

**Given** `domain.metrics.Delta(value, ci_low, ci_high, noise, noise_sources)`, où `noise_sources` liste pour chaque juge concerné son `judge_id`, son bruit (`Noise` ou `None`) et son nombre de rejeux
**When** un écart concerne deux juges
**Then** `noise` est le plus grand des deux bruits, et `None` dès que l'un manque (AR-N5) ; la fonction qui le calcule est la seule source de `noise` hors de `test_retest_noise`

**Given** un `Delta` avec `|value| ≥ noise`
**When** `web/templates/delta.html` le rend
**Then** il affiche la valeur en points, l'intervalle (ou « absent » par `absent.html` s'il manque), le bruit en verdicts et en points, et la conclusion « au-dessus du bruit »

**Given** un `Delta` avec `|value| < noise`
**When** `delta.html` le rend
**Then** la conclusion est « non interprétable — écart inférieur au bruit », suivie de l'écart minimal interprétable (« il faudrait au moins 12 verdicts sur 875 ») (UX-DR2)

**Given** un `Delta` avec `noise = None`
**When** `delta.html` le rend
**Then** la conclusion est « non interprétable — bruit non mesuré », et chaque juge est nommé avec son état : bruit connu affiché, ou « non mesuré (n rejeux sur 3 requis) »

**Given** l'affichage « non interprétable »
**When** il est rendu
**Then** il n'emploie pas le style d'une erreur : c'est une conclusion, accompagnée de sa raison
**And** des tests de gabarit couvrent les quatre cas (au-dessus, en dessous, bruit absent, deux juges dont un non mesuré)

### Story 10.4 : Consulter la stabilité des juges d'une campagne

*FRs : FR10.4, FR10.5, FR11 · AD-7, AD-13, AD-14, AD-15*

En tant qu'apprenant,
je veux une page qui donne le bruit de chaque juge d'une campagne et compare deux juges à côté de leur bruit,
afin de voir quels juges sont mesurés et quels écarts du banc je n'ai pas le droit d'interpréter.

**Acceptance Criteria:**

**Given** la campagne `pilot-20261017` importée avec ses rejeux
**When** l'apprenant ouvre la page de stabilité de la campagne
**Then** chaque juge apparaît avec son nombre de rejeux et son bruit : `opus` « 3 rejeux — 12 verdicts sur 875 (1,37 point) », `gemini-decision` « non mesuré (1 rejeu sur 3 requis) », les juges sans rejeu « non mesuré (0 rejeu sur 3 requis) »
**And** la page nomme le `bench_commit` lu et sa date d'import (AD-7)

**Given** la page de stabilité
**When** l'apprenant choisit deux juges de la campagne, par exemple `opus` et `opus-rationale`
**Then** l'écart de désaccord sur `replay_index = 0` s'affiche par `delta.html` : 7 verdicts sur 875 (0,80 point), avec son intervalle de Wilson, conclusion « non interprétable — bruit non mesuré », bruit d'`opus` 12/875 affiché et `opus-rationale` nommé « non mesuré »

**Given** `domain.metrics.wilson(successes, n)`, écrite par cette story et réutilisée par l'epic 4
**When** elle est appelée sur 12 sur 12
**Then** sa borne basse vaut environ 76 % (valeur de référence d'AD-14)

**Given** aucune clé de fournisseur configurée
**When** la page est ouverte et une comparaison choisie
**Then** tout fonctionne sans appel de LLM (CAP-11, AD-13)

**Given** une campagne sans aucun rejeu
**When** la page est ouverte
**Then** elle dit qu'aucun juge n'a de bruit mesuré et que tout écart y sera « non interprétable »

### Story 10.5 : Exercice — mesurer le bruit d'opus et défendre l'écart minimal (mixte)

*FRs : FR10.6, FR11 · AD-11, AD-13, AD-15 · NFR8*

En tant qu'apprenant,
je veux choisir moi-même la règle du bruit, calculer celui d'`opus` sur les rejeux du pilote et expliquer ce que valent les 7 écarts avec `opus-rationale`,
afin de savoir défendre sans aide qu'un écart ne se lit qu'à côté du bruit.

Story mixte : Anaël relit et scelle le texte de l'exercice et son corrigé (AD-11, NFR8). Dépend de l'epic 1 (chargeur de contenu scellé, enregistrement des réponses).

**Acceptance Criteria:**

**Given** un fichier de contenu de l'exercice dans `content/module-1/`, au `kind` d'item existant, avec `reviewed: true`, `reviewed_on` et son `sha256` dans `.reviewed.lock`
**When** l'application démarre
**Then** l'exercice est chargé ; un texte modifié après relecture est ignoré et signalé (AD-11)

**Given** l'exercice ouvert
**When** l'apprenant le consulte
**Then** il voit le nombre de verdicts différents pour chacune des 6 paires de passages d'`opus` (original et 3 rejeux), tirés de `test_retest_noise`, mais ni le bruit retenu ni la conclusion

**Given** l'exercice
**When** l'apprenant choisit une règle parmi « désaccord moyen entre deux passages », « désaccord maximal » et « part des unités instables », la justifie en une phrase, saisit le bruit (en verdicts sur 875) et l'écart minimal interprétable, puis son explication écrite des 7 écarts, et valide
**Then** les nombres sont jugés cohérents ou non avec la règle choisie, d'après `Noise` (moyenne 9,8, maximum 12, unités instables 18), et la réponse est enregistrée avant tout affichage du corrigé
**And** le corrigé explique pourquoi l'application retient le maximum (prudent et indépendant du nombre de rejeux), sans déclarer fausse une autre règle bien justifiée

**Given** la réponse enregistrée
**When** le corrigé s'affiche
**Then** l'apprenant évalue lui-même son explication contre le corrigé (« conforme », « partielle », « à reprendre »), et cette auto-évaluation est enregistrée avec la réponse et la `content_version`

**Given** aucune clé de fournisseur configurée
**When** l'apprenant fait l'exercice
**Then** il fonctionne de bout en bout sans appel de LLM ; la correction de l'explication par le correcteur (rôle C) viendra avec l'epic 2
