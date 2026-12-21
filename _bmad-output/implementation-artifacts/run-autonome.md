# Run autonome — plan et état

Fichier d'état de l'orchestrateur, à relire en premier après chaque `/clear`. Lu par `/agent-cost-kit:avancement-run`. Modèle : `agent-cost-kit/modeles/run-autonome.md`.

## Périmètre

| Périmètre | Epics | Note |
|---|---|---|
| Dans le run | Stories 8.1 à 8.6, 10.1 à 10.4 | Epic 8 (import) puis epic 10 sans son exercice, ordre conseillé par `epics.md` |
| Hors run | Stories 10.5 | Dépend de l'epic 1 (chargeur de contenu scellé), story mixte ; les epics 1 à 7, 9 et 11 à 14 ne sont pas encore découpés |

Au plus 2 stories en développement à la fois, chacune dans son worktree.
Plafond global : 5 agents actifs à la fois sous Windows (développement, revue et rebase confondus).

Sources : `_bmad-output/planning-artifacts/epics.md` (critères des stories), `_bmad-output/specs/spec-eval-dojo-lot-1/` (SPEC et compagnons), `_bmad-output/planning-artifacts/architecture/architecture-EvalDojo-2026-12-20/ARCHITECTURE-SPINE.md` (AD-1 à AD-23, stack épinglée). Pas de fiche de story à part : la story d'`epics.md` sert de fiche ; la revue va dans le corps de la PR.

## Règles

- Types : `dev` (dev-story → second-avis → reviewer → intégration), `mixte` (code par l'agent, puis « attente humaine »), `humaine` (jamais confiée à un agent). ★ = story pivot, dev-story sur Opus.
- Deux stories du même écran ou du même fichier partagé (`cli.py`, `app/ingest`, `domain/metrics`, gabarits) ne vont jamais dans la même vague. 8.4 et 8.5 partagent `cli.py` : l'une ajoute ses options après la fusion de l'autre (rebase par sous-agent Sonnet).
- Fichiers d'état du run (ce fichier, `sprint-status.yaml`) : jamais dans une PR de story. L'orchestrateur les écrit dans un worktree sur la branche `chore/etat-run` et les commite là (PR à part). `.gitattributes` : `_bmad-output/implementation-artifacts/run-autonome.md merge=union`.
- Suite complète : pas en local pendant un run parallèle, la CI de branche (Windows, Linux, macOS, posée par 8.1) la joue et sert de porte de fusion. Attente : `gh run watch <id> --interval 60`. Avant 8.1 il n'y a pas de CI : 8.1 se valide par ruff + pytest en local, puis par sa propre CI.
- Données réelles du banc : non versionnées. Tests sur fixtures synthétiques dans `tests/` ; le test d'intégration sur le pilote (`$QUALITY_BENCH_DATA`, campagne `pilot-20261017`, commit `213ff2b`) est sauté sans la variable. Le jouer en local une fois par story d'import (8.3, 8.4, 10.1, 10.2) si la variable est posée, résultat au journal.
- Prompt de dev-story, story qui touche chemins, sous-processus ou flottants (8.1, 8.3, 10.2) : rappeler la liste de portabilité POSIX de l'agent.
- Revue : ne lancer une passe du reviewer qu'avec l'état de la CI de la branche dans le prompt (`gh run list --branch <branche> --limit 1`). CI rouge : corriger d'abord. Toute CI rouge va au journal : `- AAAA-MM-JJ HH:MM · <story> · CI · rouge (<test>, <OS>) · <sha>`.
- Questions de protocole, de méthode ou de publication : dans `decisions-a-confirmer.md`, à côté de ce fichier, validées par Anaël avant la fusion de la story concernée. L'orchestrateur ne tranche que le technique.
- Fusion : la file de PR se fusionne par `scripts/file_prs.py` du kit. Journaliser `fusion` seulement après avoir vérifié `MERGED`.
- `git worktree prune` avant chaque lancement. Les worktrees ne sont supprimés qu'en fin de run (`scripts/menage_run.py` en simulation, puis `--appliquer`).
- Heure du journal : toujours prise par `date` au moment d'écrire, jamais devinée. `uv run python` sous Windows.
- Version : première release `v0.1.0` à la fin du sprint, après une CI verte de `main` sur le commit tagué et l'accord d'Anaël.

## Sessions autorisées à modifier le périmètre

- (aucune)

## Contrats partagés en cours

Noms, constantes, formats décidés tôt et envoyés par message aux agents en cours.

- Arborescence et noms : ceux du socle (`src/evaldojo/{domain,ports,app,adapters,web}`, `cli.py`, `migrations/`) ; colonnes de `verdict` = AD-21 exactement (8.2).
- Fonctions de dépôt nommées par les stories, à ne pas renommer : `latest_complete_commit` (8.5), `verdicts_for_metrics` et `replay_passes` (10.1).
- Lecteurs de la base dans `adapters.db` (seul à importer `adapters.db.schema`) ; écriture par `SqlMeasureWriter` seul, appelé par `app.ingest` seul (8.2).
- Réimport (8.5) : `app.ingest.reimport.decide(...)` puis `batch_transaction(session, batch, decision)` pour tout lot ; port de lecture `MeasureReader` (`latest_complete_commit`, `import_batch`, `committed_batch`).
- `domain.hashing.sha256_canonical` (8.3) ; `domain.metrics.test_retest_noise` et `Noise` (10.2) ; `domain.metrics.Delta` et `web/templates/delta.html` (10.3) ; `domain.metrics.wilson` (10.4).
- Avertissement « rejeu : pris en charge par CAP-10 » : supprimé par 10.1 (rejeux importés).

## Brief

- **Tâche du run** : implémenter les stories 8.1 à 8.6 puis 10.1 à 10.4 d'`epics.md`, ordre 8.1 → 8.2 → 8.3 → 8.4 · 8.5 → 8.6 → 10.1 → 10.4.
- **Intention courante** : run terminé ; en attente d'Anaël (décisions à confirmer, release v0.1.0, ménage des worktrees).
- **Plan des vagues restantes** : V0 à V7 ci-dessous.
- **Artefacts utiles** : `epics.md`, SPEC du lot 1, socle d'architecture (AD-21 pour la correspondance banc → `verdict`, AD-15 et AR-N1 à AR-N5 pour le bruit).
- **Pièges rencontrés** : —

## Sprint 1 — v0.1.0 (Epics 8 et 10)

| Vague | Stories en parallèle | Après | Fichiers ou écrans touchés |
|---|---|---|---|
| V0 | 8.1 ★ | — | `pyproject.toml`, `uv.lock`, `src/evaldojo/` (squelette), `cli.py`, `migrations/`, `.github/workflows/`, `web/` (`/health`) |
| V1 | 8.2 ★ | 8.2 ← 8.1 | `migrations/versions/`, `adapters/` (modèles, dépôt), tests d'architecture |
| V2 | 8.3 ★ | 8.3 ← 8.2 | `adapters/ingest`, `app/ingest`, `domain/hashing`, `cli.py` (`import bench`) |
| V3 | 8.4 · 8.5 | 8.4 ← 8.3 ; 8.5 ← 8.3 | 8.4 analyseurs `qb.label`, `qb.calibration_report` ; 8.5 `import_batch`, `--replace`, `--retry`, `latest_complete_commit` ; `cli.py` partagé (rebase) |
| V4 | 8.6 | 8.6 ← 8.4, 8.5 | analyseur `ed.annotation/1` (CSV, XLSX), `cli.py` (`import annotations`) |
| V5 | 10.1 · 10.2 | 10.1 ← 8.6 ; 10.2 ← 8.1 | 10.1 `adapters/ingest` (rejeux), dépôt ; 10.2 `domain/metrics` (`test_retest_noise`), `packs/` |
| V6 | 10.3 | 10.3 ← 10.2 | `domain/metrics` (`Delta`), `web/templates/delta.html`, `absent.html` |
| V7 | 10.4 | 10.4 ← 10.1, 10.3 | page de stabilité (`web/`), `domain/metrics.wilson` |

- 8.1 : Mettre en place le projet et son exploitation locale
- 8.2 : Créer le schéma des données de mesure
- 8.3 : Importer les jugements d'une campagne du banc
- 8.4 : Importer les étiquettes et le rapport de calibration du banc
- 8.5 : Réimporter sans doublon, remplacer et reprendre un lot
- 8.6 : Importer les annotations d'un tableur
- 10.1 : Importer les rejeux du banc au rang N
- 10.2 : Calculer le bruit de test-retest d'un juge
- 10.3 : Afficher un écart à côté de son bruit
- 10.4 : Consulter la stabilité des juges d'une campagne

## Journal

Une ligne par étape : `- AAAA-MM-JJ HH:MM · story · étape · résultat · commit`.

- 2026-12-21 00:00 · run · décision · plan du sprint 1 posé (10 stories, 8 vagues, 2 en parallèle) · —
- 2026-12-21 00:03 · 8.1 · dev · lancé (dev-story Opus, worktree s8.1, branche story/8.1-socle) · 99f1b3d
- 2026-12-21 00:06 · run · décision · Anaël autorise le run de nuit sur tout le périmètre (8.1 à 10.4) ; arrêt seulement sur décision ou ressource humaine · —
- 2026-12-21 00:11 · 8.1 · dev · fini (45 tests, PR #14) · a396e5c
- 2026-12-21 00:11 · 8.1 · second-avis · lancé · a396e5c
- 2026-12-21 00:13 · 8.1 · CI · verte (3 OS, run 50693034298) · a396e5c
- 2026-12-21 00:13 · 8.1 · second-avis · 1 medium (migrations/ hors paquet), 6 low · a396e5c
- 2026-12-21 00:13 · 8.1 · review · lancée (Opus) · a396e5c
- 2026-12-21 00:17 · 8.1 · review · prête, 0 Important, 3 low corrigés (CI verte run 50693502540) · 92e2a76
- 2026-12-21 00:17 · 8.1 · fusion · PR #14 MERGED · 89e0dc2
- 2026-12-21 00:17 · 8.2 · dev · lancé (dev-story Opus, worktree s8.2, branche story/8.2-schema) · 89e0dc2
- 2026-12-21 00:18 · run · décision · 10.2 avancée de V5 à V1 (dépend seulement de 8.1, fichiers disjoints de 8.2 : domain/metrics, packs/) · —
- 2026-12-21 00:18 · 10.2 · dev · lancé (dev-story Sonnet, worktree s10.2, branche story/10.2-bruit) · 89e0dc2
- 2026-12-21 00:21 · 8.1 · CI main · verte après fusion · 89e0dc2
- 2026-12-21 00:21 · 10.2 · dev · fini (64 tests, 2 sautés sans QUALITY_BENCH_DATA, PR #15) · b3a72ba
- 2026-12-21 00:21 · 10.2 · second-avis · lancé · b3a72ba
- 2026-12-21 00:25 · 10.2 · second-avis · 1 medium (clé d'instrument du test pilote ≠ AD-21), 3 low · b3a72ba
- 2026-12-21 00:25 · 10.2 · CI · verte (3 OS, run 50694028883) · b3a72ba
- 2026-12-21 00:25 · 10.2 · review · lancée (Opus) · b3a72ba
- 2026-12-21 00:26 · 8.2 · dev · fini (100 tests, PR #16) · bc5df4f
- 2026-12-21 00:26 · 8.2 · second-avis · lancé · bc5df4f
- 2026-12-21 00:26 · 8.2 · décision · séparateur « | » refusé hors item_key dans dedup_key (évite deux clés identiques pour des lignes différentes) ; choix technique, à signaler à Anaël · bc5df4f
- 2026-12-21 00:29 · 10.2 · review · acceptable, 1 medium corrigé (clé d'instrument du test pilote alignée sur AD-21), 1 low corrigé ; CI verte run 50694628833 · a07838a
- 2026-12-21 00:29 · 10.2 · fusion · PR #15 MERGED · 26f64d5
- 2026-12-21 00:29 · 8.2 · CI · verte (3 OS, run 50694575222) · bc5df4f
- 2026-12-21 00:29 · 8.2 · second-avis · 1 medium (test AD-6 contournable), 5 low ; aucun manque bloquant pour 8.3 à 10.1 · bc5df4f
- 2026-12-21 00:29 · 8.2 · review · lancée (Opus, avec rebase sur 26f64d5) · bc5df4f
- 2026-12-21 00:29 · run · décision · 10.3 avancée (dépend seulement de 10.2 ; fichiers web/templates et domain/metrics disjoints de 8.2) · —
- 2026-12-21 00:29 · 10.3 · dev · lancé (dev-story Sonnet, worktree s10.3, branche story/10.3-delta) · 26f64d5
- 2026-12-21 00:31 · 10.3 · dev · fini (84 tests, jinja2 3.1.6 ajouté, PR #17) · ee39df3
- 2026-12-21 00:31 · 10.3 · second-avis · lancé · ee39df3
- 2026-12-21 00:33 · 10.3 · CI · verte (3 OS, run 50695061519) · ee39df3
- 2026-12-21 00:33 · 10.3 · second-avis · 2 medium (minimum interprétable arrondi sous le seuil, NaN classé au-dessus du bruit), 4 low · ee39df3
- 2026-12-21 00:33 · 10.3 · review · lancée (Opus) · ee39df3
- 2026-12-21 00:35 · 8.2 · review · approuvée, 2 Important corrigés (test AD-6 durci, noms de CHECK doublés), rebase sur 26f64d5 ; CI verte run 50695311688 · 85df424
- 2026-12-21 00:35 · 8.2 · fusion · PR #16 MERGED · 7892a78
- 2026-12-21 00:35 · 8.2 · décision · lecteurs de la base (latest_complete_commit, verdicts_for_metrics, replay_passes) dans adapters.db, seul module autorisé à importer le schéma (AD-6 durci) · 7892a78
- 2026-12-21 00:35 · 8.3 · dev · lancé (dev-story Opus, worktree s8.3, branche story/8.3-import-bench) · 7892a78
- 2026-12-21 00:37 · 10.3 · review · bonne pour fusion, 3 Important corrigés (seuil arrondi vers le haut, NaN refusé, −0,00) ; CI verte run 50695460773 · 66d073f
- 2026-12-21 00:37 · 10.3 · fusion · PR #17 MERGED · 7154e31
- 2026-12-21 00:37 · 10.3 · décision · NaN ou infini dans un écart ou un bruit : erreur explicite, pas « non interprétable » (AD-8, AD-15) ; unité portée explicitement par Noise/Delta reportée à 10.4 ou à l'epic 4 · 7154e31
- 2026-12-21 00:45 · 10.3 · CI main · verte après fusion · 7154e31
- 2026-12-21 00:45 · 8.3 · dev · fini (187 tests, 3 sautés sans QUALITY_BENCH_DATA ; rebasé sur 7154e31 ; PR #18) · c28fda4
- 2026-12-21 00:45 · 8.3 · second-avis · lancé · c28fda4
- 2026-12-21 00:45 · 8.3 · décision · disposition des données : --data = racine du banc, dossiers sous campaigns/<c>/judgment-<juge>/ ; le lecteur du test pilote de 10.2 sera aligné dans la revue de 8.3 ; -replay-N rejeu seulement pour N ≥ 2 (AD-21) · c28fda4
- 2026-12-21 00:48 · 8.3 · second-avis · 2 medium (exceptions hors IntegrityError non rattrapées, splitlines coupe sur U+2028), 5 low · c28fda4
- 2026-12-21 00:50 · 8.3 · CI · verte (3 OS, run 50696524290) · c28fda4
- 2026-12-21 00:50 · 8.3 · review · lancée (Opus, avec alignement du lecteur pilote de 10.2) · c28fda4
- 2026-12-21 00:55 · 8.3 · review · bon pour fusion, 2 Important corrigés (découpage JSONL, substituts UTF-16), lecteur pilote de 10.2 aligné ; CI verte run 50697236509 · ddff933
- 2026-12-21 00:55 · 8.3 · fusion · PR #18 MERGED · b024302
- 2026-12-21 00:55 · 8.4 · dev · lancé (dev-story Sonnet, worktree s8.4) · b024302
- 2026-12-21 00:55 · 8.5 · dev · lancé (dev-story Opus : suppression sous --replace, transactions ; worktree s8.5) · b024302
- 2026-12-21 01:03 · 8.5 · dev · fini (243 tests, PR #19) · fd35299
- 2026-12-21 01:03 · 8.5 · second-avis · lancé · fd35299
- 2026-12-21 01:03 · 8.5 · décision · sha changé refusé sans lot failed ; --retry crée un nouveau lot et garde le lot failed en historique ; --replace rattache les items de l'ancien lot au nouveau ; labels.jsonl toujours relu à sha égal (AD-9), idempotent par dedup_key — à intégrer par 8.4 au rebase · fd35299
- 2026-12-21 01:05 · run · décision · données réelles du banc trouvées sur le poste (slm-quality-bench/data/quality_bench) : QUALITY_BENCH_DATA posée pour les essais locaux · —
- 2026-12-21 01:05 · 8.3 · pilote · test de contrat AD-19 (875 key) vert sur données réelles · b024302
- 2026-12-21 01:05 · 10.2 · pilote · opus = 12/875 et gemini-decision = None vérifiés sur données réelles (77 tests ciblés verts) · b024302
- 2026-12-21 01:05 · 8.5 · CI · verte (3 OS, run 50698315766) · fd35299
- 2026-12-21 01:05 · 8.4 · dev · fini (270 tests ; pilote : 100 étiquettes acceptées, rapport importé, écarts au protocole 12 négatives sur 30 et 1 annotateur sur 3) · 3646423
- 2026-12-21 01:07 · 8.5 · second-avis · 3 medium (--retry sans --bench-repo, date d'import qui bascule sous --replace, lots 8.4 absents), 4 low · fd35299
- 2026-12-21 01:07 · 8.5 · review · lancée (Opus) · fd35299
- 2026-12-21 01:14 · 8.5 · review · approuvée, 2 Important corrigés (date d'import stable sous --replace, --retry --bench-repo) ; essai réel pilote conforme ; CI verte run 50699136792 · dea0a13
- 2026-12-21 01:14 · 8.5 · fusion · PR #19 MERGED (2e essai après une erreur GraphQL passagère) · 252d73f
- 2026-12-21 01:14 · 8.5 · décision · date d'import d'un commit = premier lot committed (stable face à --replace, AD-7) · 252d73f
- 2026-12-21 01:14 · 8.4 · rebase · lancé (même agent Sonnet : rebase sur 252d73f, intégration decide/batch_transaction, étiquettes relues sans doublon, --retry étendu) · 3646423
- 2026-12-21 01:18 · 8.4 · rebase · fini (306 tests ; pilote : relance → étiquettes « 100 déjà importées », rapport ignoré, latest_complete_commit = 213ff2b ; PR #20) · fad1a3a
- 2026-12-21 01:18 · 8.4 · second-avis · lancé · fad1a3a
- 2026-12-21 01:22 · 8.4 · CI · verte (3 OS, run 50699968846) · fad1a3a
- 2026-12-21 01:22 · 8.4 · second-avis · 1 high (--replace des étiquettes après relectures incrémentales → UNIQUE violé), 2 medium (totaux de protocole tous commits confondus, taux null acceptés), 3 low · fad1a3a
- 2026-12-21 01:22 · 8.4 · review · lancée (Opus) · fad1a3a
- 2026-12-21 01:27 · 8.4 · review · acceptable, 2 Important corrigés (--replace remplace tous les lots du chemin, totaux de protocole par commit) ; taux null gardés (présents dans le rapport réel) ; CI verte run 50700767179 · 37731ad
- 2026-12-21 01:27 · 8.4 · second-avis · relancé sur le seul correctif (touche la suppression de 8.5) · 37731ad
- 2026-12-21 01:27 · 8.4 · décision · écarts au protocole comptés par bench_commit (une étiquette est rattachée à son commit, décision 8.2) · 37731ad
- 2026-12-21 01:30 · 8.4 · second-avis · correctif sans high (suppressions limitées au triplet, rollback vérifié) ; 1 medium = question de spec (protocole par commit ou par campagne) · 37731ad
- 2026-12-21 01:30 · 8.4 · fusion · PR #20 MERGED · 65faff4
- 2026-12-21 01:30 · 8.6 · dev · lancé (dev-story Sonnet, worktree s8.6) · 65faff4
- 2026-12-21 01:37 · 8.6 · dev · fini (332 tests ; pilote : 2 acceptées, 1 refusée pour incohérence avec le banc ; PR #21) · 9669c40
- 2026-12-21 01:37 · 8.6 · second-avis · lancé · 9669c40
- 2026-12-21 01:39 · 8.6 · CI · verte (3 OS, run 50701965461) · 9669c40
- 2026-12-21 01:39 · 8.6 · second-avis · 4 medium (en-têtes et label tolérants, pseudonyme rogné, incohérence sur deux commits), 3 low · 9669c40
- 2026-12-21 01:39 · 8.6 · décision · lettre du critère : en-têtes, label et pseudonymes exacts (question 11 laissée à Anaël) · 9669c40
- 2026-12-21 01:39 · 8.6 · review · lancée (Opus) · 9669c40
- 2026-12-21 01:47 · 8.6 · review · acceptable, 4 Important corrigés (lettre du critère, incohérence sur deux commits) ; CI verte run 50702806418 · 94b2ef4
- 2026-12-21 01:47 · 8.6 · fusion · PR #21 MERGED · 2c312e2
- 2026-12-21 01:47 · 10.1 · dev · lancé (dev-story Opus, worktree s10.1) · 2c312e2
- 2026-12-21 01:56 · 10.1 · dev · fini (356 tests avec données réelles ; pilote : opus 875 × 4 rangs, bruit 12/875 via replay_passes, relance sans ajout ; PR #22) · a11586e
- 2026-12-21 01:56 · 10.1 · second-avis · lancé · a11586e
- 2026-12-21 01:56 · run · décision · 10.4 empilée sur la branche de 10.1 (contrats verdicts_for_metrics, replay_passes posés) pour gagner une vague ; rebase après fusion de 10.1 · a11586e
- 2026-12-21 01:56 · 10.4 · dev · lancé (dev-story Sonnet, worktree s10.4, branche story/10.4-stabilite) · a11586e
- 2026-12-21 01:59 · 10.1 · CI · verte (3 OS, run 50704033035) · a11586e
- 2026-12-21 01:59 · 10.1 · second-avis · 2 medium (avertissement compte les dossiers et non les rejeux rangés, rejeu importé avant son original), 4 low · a11586e
- 2026-12-21 01:59 · 10.1 · review · lancée (Opus, signatures du lecteur figées pour 10.4) · a11586e
- 2026-12-21 01:59 · 10.4 · dev · fini (371 tests avec données réelles ; pilote : opus « 3 rejeux — 12 verdicts sur 875 (1,37 point) », opus vs opus-rationale 7/875, non interprétable — bruit non mesuré) · ad61bb8
- 2026-12-21 01:59 · 10.4 · second-avis · lancé sur le diff propre à 10.4 (a11586e..ad61bb8) · ad61bb8
- 2026-12-21 02:01 · 10.4 · second-avis · 1 medium (commit re-résolu à chaque appel : page pouvant mêler deux commits), 5 low ; revue après fusion de 10.1 · ad61bb8
- 2026-12-21 02:07 · 10.1 · review · acceptable, 2 Important corrigés (rejeux rangés comptés en base, rejeu resté à part signalé et rangé par --replace) ; CI verte run 50704963169 · 0c6486b
- 2026-12-21 02:07 · 10.1 · fusion · PR #22 MERGED · a50b4f7
- 2026-12-21 02:07 · 10.4 · rebase · sur a50b4f7 sans conflit, 32 tests ciblés verts avec données réelles ; PR #23 · 753ae1c
- 2026-12-21 02:10 · 10.4 · CI · verte (3 OS, run 50705352603) · 753ae1c
- 2026-12-21 02:10 · 10.4 · review · lancée (Opus, avec harmonisation de « point » dans delta.html) · 753ae1c
- 2026-12-21 02:18 · 10.4 · review · acceptable, 1 Important corrigé (commit nommé passé à chaque lecture), 3 low corrigés, « point » harmonisé ; CI verte run 50706178464 ; page revérifiée sur le pilote réel par l'orchestrateur · af15266
- 2026-12-21 02:18 · 10.4 · fusion · PR #23 MERGED · 98ab820
- 2026-12-21 02:18 · run · fin · 10 stories fusionnées (8.1 à 8.6, 10.1 à 10.4) ; suite complète sur main avec données réelles : 388 tests verts ; 10.5 hors run ; release v0.1.0 en attente de l'accord d'Anaël · 98ab820
