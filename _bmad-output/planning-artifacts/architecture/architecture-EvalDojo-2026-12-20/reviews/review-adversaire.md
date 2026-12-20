# Revue adversaire du socle d'architecture — EvalDojo lot 1

Cible : `ARCHITECTURE-SPINE.md` (AD-1 à AD-18), lu avec `donnees-et-formats.md` et `roles-du-juge.md`. Le socle n'a pas été modifié.
Méthode : pour chaque trou, deux stories (ou modules) A et B qui respectent tous les AD à la lettre et se construisent pourtant de façon incompatible, puis la Rule qui ferme le trou.
Légende : C = critique, H = haute, M = moyenne, B = basse.

**Verdict : le socle fixe bien les frontières (qui écrit, qui appelle), mais pas les formes partagées ; 24 trous trouvés, dont 5 critiques, à fermer avant de découper les stories.**

## Synthèse

| # | Trou | Gravité |
| --- | --- | --- |
| T1 | Clé d'item : `item_id` (annotation), `key` (qb.label / qb.judgment), `(dataset_id, item_key)` (AD) ne sont pas reliés | C |
| T2 | `prompt_hash` d'un lancement apprenant change à chaque item : aucune série possible (AD-5 × AD-7) | C |
| T3 | Deux propriétaires de la fiche d'instrument : `models.yaml` contre données importées | C |
| T4 | Doublons sur colonnes NULL (`rubric_version`) : la contrainte unique SQL ne les voit pas | C |
| T5 | Écriture du journal `pending` : même transaction que la requête web, ou transaction propre ? Plantage et lignes `pending` orphelines | C |
| T6 | Statut de `run` : un seul état écrit (`stopped_budget`) ; les autres, et la course sur le cumul dépensé, sont libres | H |
| T7 | Appels sans lancement d'exercice (notation, entretien) : quel `run`, quel plafond ? | H |
| T8 | Même référence humaine dans `label` et `annotation` : laquelle lit CAP-9 ? | H |
| T9 | Qui crée `dataset` et `item` ? Aucun propriétaire (AD-6 ne les cite pas) | H |
| T10 | Valeurs de `verdict` non normalisées (qb.judgment contre ed.verdict contre étiquettes) | H |
| T11 | Import partiel : transaction, rejeu d'une campagne déjà importée avec lignes refusées, trois éléments d'une campagne | H |
| T12 | Déclencheur de l'écriture d'une preuve (AD-18) et rejeu | H |
| T13 | Note contestée / renotation : plusieurs lignes `grade` pour une tentative, quel panel compte | H |
| T14 | Seuils provisoires : `grading.yaml` à la lecture contre preuve figée | H |
| T15 | Composition et normalisation du gabarit de prompt avant hash (CRLF, Unicode, `params`) | M |
| T16 | Lien `verdict` ↔ `llm_call` absent : coût et provenance d'un verdict d'exercice | M |
| T17 | Rôle vérifié par la passerelle : qui le déclare, où se contrôle la diversité du panel | M |
| T18 | Disponibilité sans clé : modèles locaux (sans clé) et `available(role)` | M |
| T19 | Idempotence des paquets publics (pas de `campaign_id`/`bench_commit`) | M |
| T20 | Réimport d'une campagne à un nouveau `bench_commit` : doublon ou remplacement | M |
| T21 | Bruit de `Delta` : d'où vient `noise` quand il n'y a pas de rejeu | M |
| T22 | Identité de l'annotateur et de l'apprenant (`annotator_id` contre `learner_id`) | B |
| T23 | `purpose = decision_note` fixé par l'appelant | B |
| T24 | Valeur de `reviewed` / `content_version` sur contenu modifié après relecture | B |

---

## Trous critiques

### T1 — Clé d'item (C)

- **Paire.** Story A (import qb.label/qb.judgment) range l'item sous `(dataset_id = campaign_id, item_key = key)`. Story B (import des annotations CSV) n'a que `item_id`, sans colonne `dataset_id`, et range l'item sous `(dataset_id = "fr-multiannotateur", item_key = item_id)`. Les deux respectent AD-9 et la convention « un item se désigne par `(dataset_id, item_key)` ». Les 60 critères tirés du pilote ne se rejoignent plus : l'α de Krippendorff et la comparaison à `label` ne trouvent aucun couple. Variante : la `key` de `qb.label/1` et celle de `qb.judgment/1` peuvent ne pas être la même chaîne (préfixe de campagne, casse, identifiant de critère contre identifiant de réponse).
- **Pourquoi c'est un trou.** `donnees-et-formats.md` donne `item_id` ; le socle donne `item_key` et `dataset_id` ; `source_key` est cité sans être défini.
- **Rule proposée (AD-19).** Un item est identifié par `(dataset_id, item_key)` ; `item_key` est la valeur brute de `key` (qb.label, qb.judgment) ou de `item_id` (ed.annotation, ed.verdict), sans transformation. `dataset_id` = `campaign_id` pour le banc, `pack_id` pour un paquet, et, pour une annotation, une colonne ou un paramètre `--dataset` obligatoire de la commande `import` (jamais déduit). Un import refuse tout enregistrement dont `(dataset_id, item_key)` n'existe pas dans `item`, sauf ses propres items (AD-20) ; un test de contrat vérifie, sur un échantillon du banc, que chaque `key` de `qb.judgment/1` retrouve une `key` de `qb.label/1`.

### T2 — `prompt_hash` et série (C)

- **Paire.** Story CAP-7 (`judge_exercise`) calcule `prompt_hash` sur la requête complète : le `messages` contient la sortie jugée, donc un hash par item. Story CAP-5/CAP-10 (séries, AD-7) regroupe par `(model_id, prompt_hash, rubric_version)`. Chaque verdict d'exercice forme alors sa propre série d'un élément. Côté banc importé (hash opaque, un seul par juge, sans doute celui du gabarit), la série existe. Les deux stories respectent AD-5 et AD-7.
- **Rule proposée (AD-5 resserré).** `llm_call.prompt_hash` = hash de la requête complète (preuve d'appel). Un verdict porte en plus `instrument_prompt_hash` = hash du gabarit rendu **sans** les champs d'item (même fonction `domain.hashing`, entrée `{"system", "template", "params"}`), seul utilisé par la clé d'instrument d'AD-7. Un hash importé remplit `instrument_prompt_hash`, rien d'autre.

### T3 — Fiche d'instrument : deux propriétaires (C)

- **Paire.** Story CAP-5 (visionneuse) construit la fiche d'un juge à partir des champs importés du verdict (`model`, `provider`, `prompt_hash`, calibration absente → « absent », AD-8). Story CAP-14 / CAP-7 construit la fiche à partir de `models.yaml` (`calibration`, `non_mesuré`). Pour `opus` (rôles A, B et C) : la première affiche « absent » pour TPR, la seconde « non mesuré », ou deux valeurs de TPR différentes (rapport de calibration importé contre fichier). AD-8 interdit de compléter l'import depuis une autre source, AD-3 donne la calibration à `models.yaml` : rien ne dit laquelle gagne ni comment un verdict importé rejoint une entrée du registre (`judge_id` contre `model_id` daté, absent des verdicts du banc).
- **Rule proposée (AD-20).** La fiche d'instrument est une vue calculée par `domain.instruments`, jamais stockée, avec deux blocs séparés et étiquetés par leur source : « Verdict » (champs de la ligne importée, NULL → « absent ») et « Registre » (`models.yaml`, jamais lu pour compléter le bloc 1). La jointure se fait par `judge_id` → `models.yaml:judge_aliases`, table explicite versionnée ; sans entrée, le bloc « Registre » indique « hors registre ». La calibration importée (`calibration-report.json`) est stockée à part (`calibration_report`, origine banc) et n'écrase jamais `models.yaml:calibration`.

### T4 — Doublons et NULL (C)

- **Paire.** Story A pose `UNIQUE(item, judge, rubric_version)` en base. Story B (import banc) importe des verdicts avec `rubric_version = NULL` (AD-8 le veut). SQLite, comme SQL, traite deux NULL comme distincts : le même rejeu est inséré deux fois, et le test du doublon en Python (autre story) ne rejoint pas la contrainte. AD-9 le dit, sans dire comment.
- **Rule proposée (AD-9 resserré).** La détection de doublon utilise une clé de déduplication calculée (`dedup_key` = `sha256` de `dataset_id|item_key|judge_ou_annotateur|coalesce(rubric_version,'∅')|batch_scope`) en colonne `UNIQUE`, jamais une contrainte sur colonnes NULLables. `batch_scope` = `campaign_id` pour un verdict banc.

### T5 — Journal `pending` et plantage (C)

- **Paire.** Story A (passerelle) écrit `pending` dans la session de la requête FastAPI ; la requête échoue après l'appel facturé : rollback, aucune trace de l'appel payé. Story B (passerelle d'un autre usage, CLI) committe tout de suite. Les deux suivent AD-5 (« écrit la ligne `pending` »). Inversement, un processus tué entre `pending` et `ok` laisse une ligne `pending` éternelle ; AD-4 ne dit pas si son pire cas compte dans le cumul dépensé.
- **Rule proposée (AD-5 resserré).** La ligne `pending` est écrite et committée dans une transaction propre (session distincte) avant l'appel, et la transition (`ok` | `error` | `refused`) dans une autre, avant tout travail d'application. Au démarrage, toute ligne `pending` plus ancienne que le délai d'appel devient `error` avec `error_kind = 'orphaned'` ; une ligne `pending` ou `orphaned` compte à son pire cas dans le cumul dépensé du lancement.

---

## Trous de gravité haute

### T6 — Statut de `run` et course sur le cumul (H)

- **Paire.** Story A (passerelle) écrit `stopped_budget`. Story B (`judge_exercise`) écrit `running`, `done`, `cancelled`, `failed` selon son propre vocabulaire. L'interface (htmx) lance plusieurs appels de front : deux appels vérifient `dépensé + pire_cas ≤ budget` en parallèle, tous deux passent, la somme dépasse.
- **Rule proposée (AD-4 resserré).** `run.status` ∈ {`created`, `running`, `done`, `cancelled`, `stopped_budget`, `failed`} ; seule `LLMGateway` écrit `stopped_budget` et `failed`, seul le cas d'usage propriétaire écrit `created`/`running`/`done`/`cancelled`, par `RunRepository.transition()`, qui refuse toute transition hors du graphe. La vérification du plafond et l'écriture `pending` se font dans une seule transaction qui verrouille la ligne `run` (`BEGIN IMMEDIATE` en SQLite) ; `dépensé` = somme du coût des appels `ok` + pire cas des `pending`.

### T7 — Appels hors exercice : quel `run` (H)

- **Paire.** Story CAP-2/13 (notation, entretien) appelle la passerelle avec `run = None` (aucun lancement, donc aucun plafond, AD-2 n'impose pas de `run`). Story CAP-12 exige « chaque lancement porte `budget_usd` ». Les deux respectent AD-4.
- **Rule proposée (AD-4 resserré).** Tout appel porte un `run_id` non nul ; la notation d'une tentative, l'entretien et la validation du correcteur créent chacun un `run` de `kind` ∈ {`exercise`, `grading`, `interview`, `validation`} avec un `budget_usd` pris dans `Settings` (valeur par défaut explicite). La passerelle refuse (`BudgetExceeded`) tout appel sans `run` ouvert.

### T8 — Référence humaine : `label` ou `annotation` (H)

- **Paire.** Story CAP-9 (référence humaine) calcule κ et accord brut à partir de `label` (les 100 étiquettes d'Anaël importées en `qb.label/1`). Story CAP-8 (annotations) écrit les étiquettes d'Anaël du jeu français dans `annotation`. Pour les 60 critères tirés du pilote, Anaël existe dans les deux tables, avec possiblement deux valeurs. `label.null` (non étiqueté) ne figure pas dans `annotation`.
- **Rule proposée (AD-6 resserré).** `label` est la référence mono-annotateur d'une campagne (un seul auteur, importée telle quelle) ; `annotation` est le registre des annotateurs multiples. Une métrique d'accord entre humains lit uniquement `annotation` ; une métrique juge contre référence lit `label` si le jeu n'a qu'un annotateur, sinon le consensus de `annotation` (règle de consensus fixée dans `domain.metrics.consensus`, jamais redéfinie). Un même item ne peut recevoir une étiquette de même auteur dans les deux tables : l'import refuse l'incohérence.

### T9 — Propriétaire de `dataset` et `item` (H)

- **Paire.** AD-6 donne `verdict`, `label`, `annotation` à `app.ingest`, mais pas `dataset` ni `item`. Story A (contenu pédagogique) les crée à partir de `content/` ; Story B (import) les crée au vol, à la première ligne vue. Même `(dataset_id, item_key)`, deux lignes ou une violation de clé étrangère.
- **Rule proposée (AD-6 étendu).** `app.ingest` est aussi seul propriétaire de `dataset` et `item` : le chargeur de contenu les remet à `ingest.register_items()` au démarrage (idempotent, par `(dataset_id, item_key)`) ; un import banc ou paquet les crée avant toute ligne qui s'y rattache ; une annotation ou un verdict dont l'item n'existe pas est refusé (cf. T1).

### T10 — Valeurs d'un verdict (H)

- **Paire.** Story A stocke `verdict` tel que `qb.judgment/1` le donne (par ex. `pass`/`fail`, ou booléen) ; story B (ed.verdict, juge d'exercice) stocke `true`/`false`/`undecidable` comme les étiquettes. Les métriques (TPR, TNR) comparent `verdict` à `label` : certaines lignes ne correspondent jamais.
- **Rule proposée (AD-9 / conventions).** `verdict.value` est normalisé à l'import en `true` | `false` | `undecidable` | `null` (non rendu) ; la valeur brute est conservée dans `verdict.raw_value` ; la table de correspondance de chaque schéma (`qb.judgment/1`, `ed.verdict/1`) vit dans son analyseur et est testée. Une valeur hors table refuse la ligne.

### T11 — Transaction d'import partiel (H)

- **Paire.** Story A : une transaction par fichier ; une ligne invalide est écartée, mais un doublon de base fait échouer toute la transaction. Story B : une transaction par ligne, `import_batch` écrit à la fin (absent si plantage à mi-parcours). AD-9 : « une campagne est importée une fois par `(campaign_id, bench_commit)` » : si 3 lignes sur 100 sont refusées, la campagne est-elle importée ? Le rejeu après correction est-il refusé comme « déjà importé » ? Les trois éléments (étiquettes, jugements, rapport de calibration) sont-ils importés ensemble ?
- **Rule proposée (AD-9 resserré).** Un import est une transaction unique par fichier de schéma, avec `import_batch` écrit dans la même transaction (état `committed` ou `failed`, jamais intermédiaire). La contrainte « une fois » porte sur `(campaign_id, bench_commit, schema_id)` et ne vaut que pour les lots `committed` ; un lot `failed` ne la bloque pas. Les lignes refusées sont rejouables par `import --retry <batch_id>` sur le fichier corrigé, dans un nouveau lot qui ne duplique pas les lignes déjà acceptées (déduplication T4). Les trois éléments d'une campagne sont trois lots indépendants ; une campagne est « complète » si les trois sont `committed`, et l'écran le dit.

### T12 — Déclencheur d'une preuve (H)

- **Paire.** Story A (CAP-3 positionnement) écrit l'instantané `evidence` à la fin de la dernière question (POST). Story B (CAP-13) écrit la sienne au premier `GET` de la page « résultat » (donc deux fois si l'apprenant recharge ; et AD-13 interdit les écritures déclenchées par `GET` seulement pour les LLM). Les deux respectent AD-18.
- **Rule proposée (AD-18 resserré).** Une preuve est écrite uniquement par `app.evidence.freeze(kind, subject_id)`, appelée depuis une action `POST` explicite ; jamais par un `GET`. Idempotence : `UNIQUE(learner_id, kind, subject_id)` ; un second appel renvoie l'instantané existant. Un nouvel instantané du même sujet (nouvelle passation) crée une nouvelle `subject_id`.

### T13 — Note contestée, renotation (H)

- **Paire.** Story A (CAP-2) relance la notation quand l'apprenant « conteste » la note : ajoute deux nouvelles lignes `grade` pour la même tentative. Story B (classement, AD-12) lit « la » note : prend la première ou la dernière, ou toutes (4 notes, panel de 2 familles faussé). Variante : un modèle du panel indisponible → une seule note, « non tranché » ou réussite ?
- **Rule proposée (AD-12 resserré).** `grade` porte `grading_round` (entier) ; le classement lit exactement les deux notes de la dernière ronde complète (un modèle par famille). Une ronde incomplète est « en attente de notation » (jamais un classement). Une contestation ouvre une ronde par `app.grading.regrade()` (seul chemin d'écriture), limitée à N par tentative (`Settings`) et le journal de la ronde précédente reste lisible.

### T14 — Seuils provisoires et preuve (H)

- **Paire.** Story A (CAP-14) passe `provisional: false` dans `grading.yaml` et change les seuils. Story B (lecture d'une preuve passée) recalcule classement et réussite « à la lecture » (AD-12) avec les nouveaux seuils : les preuves figées affichent un résultat qui ne correspond plus à leur instantané. Deux fichiers (`grading.yaml` et `models.yaml:calibration`) changent à la main, non atomique.
- **Rule proposée (AD-12 / AD-18).** `grading.yaml` porte `version` ; `grade`, `attempt` et toute preuve enregistrent `grading_rules_version`. Le calcul à la lecture reçoit la version de la ligne lue ; l'application charge toutes les versions de `grading.yaml` (liste ajout seul). La fin de « provisoire » est une nouvelle version, jamais une édition, et la même modification commit met à jour `models.yaml:calibration`.

---

## Trous de gravité moyenne

### T15 — Gabarits de prompt et hash (M)
- **Paire.** Story A charge le gabarit depuis `content/` sous Windows (fin de ligne CRLF) et le hash ; Story B (CI Linux, LF). Même gabarit, hash différent. Variante : `params` contient `max_tokens` que le plafond peut abaisser, ou des paramètres que l'adaptateur ajoute après le hash (`temperature` par défaut du fournisseur) ; ou JSON `ensure_ascii=False` sans normalisation Unicode (é précomposé contre décomposé).
- **Rule (AD-5 resserré).** Avant hash, tout texte est normalisé en NFC et en LF ; le chargeur de contenu lit en `newline=None` et UTF-8. `params` = jeu fermé explicite (`temperature`, `max_tokens`, `top_p`, `seed`, `response_format`) renseigné **avant** le hash, y compris les valeurs par défaut ; l'adaptateur n'ajoute aucun paramètre qui ne soit pas dans le hash. Un gabarit de prompt est composé par `domain.prompts.render(template, variables)`, seule fonction de rendu, dont la sortie est le `system` et le `messages` hachés. Le fichier `.gitattributes` fixe `eol=lf` pour `content/`.

### T16 — Lien `verdict` ↔ `llm_call` (M)
- **Paire.** Story A (juge d'exercice) enregistre le verdict avec `run_id` seulement ; Story B (coût par verdict, visionneuse) cherche l'appel : l'ER relie `GRADE` à `LLM_CALL`, pas `VERDICT`. Impossible de retrouver le prompt complet, la version renvoyée par le fournisseur, ni le coût d'un verdict.
- **Rule (AD-6 / AD-5).** `verdict.llm_call_id` est obligatoire pour `origin = learner_run` (nul pour les autres) ; `ingest.record_learner_verdicts()` le reçoit de la passerelle, jamais du cas d'usage.

### T17 — Rôle et diversité du panel (M)
- **Paire.** Story A (grading) appelle la passerelle avec `role = "C"` pour un modèle admis aux rôles B et C ; Story B (juge d'exercice) passe `role = "B"` avec un modèle admis seulement au rôle C : AD-2 « vérifie le rôle » sans dire qui le déclare. La règle « deux familles différentes » (AD-12) et « examinateur d'une autre famille que le préparateur du cas » (rôle D) n'ont pas de point de contrôle.
- **Rule (AD-2 / AD-12).** Le rôle est une propriété du `RunKind` (T7) fixée à la création du `run`, pas du paramètre de l'appel ; la passerelle refuse un modèle non admis à ce rôle. Le choix du panel est une fonction unique `domain.pedagogy.select_panel(models)` qui refuse deux modèles de même `family` ; le rôle D reçoit `case_author_family` et refuse la même famille.

### T18 — Disponibilité sans clé (M)
- **Paire.** `available(role)` calculé « d'après les variables de clé présentes » : un modèle local (`llama-server`, `Ollama`) n'a pas de clé, donc disponible toujours (Story A) ou jamais (Story B), alors que le serveur n'est pas lancé.
- **Rule (AD-13).** La disponibilité est `key_present` (si `key_env` déclarée) ET, pour `base_url_env`, la présence de la variable ; la joignabilité d'un modèle local se teste à la demande (ping lors de la sélection, jamais au `GET`), et un échec est `ProviderUnavailable`.

### T19 — Idempotence d'un paquet public (M)
- **Paire.** Un paquet `ed.verdict/1` n'a ni `campaign_id` ni `bench_commit` ; AD-9 ne donne la règle « une fois » que pour une campagne : un second `pack` réimporte MT-Bench.
- **Rule (AD-9).** L'unicité d'un paquet est `(pack_id, pack_sha256)` ; réimporter le même est un no-op signalé, un `sha256` différent pour le même `pack_id` est refusé sauf `--replace` explicite qui supprime les lignes de l'ancien lot (seul cas de suppression).

### T20 — Nouveau `bench_commit` d'une campagne connue (M)
- **Paire.** Le banc republie la campagne avec correction (nouveau commit) : Story A insère à côté (doublons logiques, deux séries concurrentes) ; Story B remplace.
- **Rule (AD-9 / AD-7).** Un nouveau `bench_commit` crée un nouveau lot sans toucher à l'ancien ; `bench_commit` entre dans la clé de déduplication (T4) et les calculs cumulatifs filtrent sur un seul commit par campagne (le plus récent importé) ; l'écran l'indique.

### T21 — Source du bruit de `Delta` (M)
- **Paire.** Story A calcule `noise` sur les rejeux (`opus-replay`) ; Story B (juge d'exercice, aucun rejeu) passe `noise = None`, donc « non interprétable » toujours, ou une valeur par défaut codée dans le gabarit.
- **Rule (AD-15).** `noise` est calculé par `domain.metrics.test_retest_noise(replays)` uniquement ; sans rejeu de la même clé d'instrument, `noise = None`. Aucune constante de bruit hors de cette fonction.

---

## Trous de gravité basse

- **T22 — Annotateur et apprenant (B).** `annotator_id` (pseudonyme) et `learner_id` sont deux espaces d'identifiants ; Anaël annotateur et Anaël apprenant ne se rejoignent pas. Rule : `annotator_id` n'est jamais une clé étrangère ; une table `annotator` (pseudonyme, `learner_id` nullable) est tenue par `app.ingest`.
- **T23 — `purpose` fixé par l'appelant (B).** AD-17 compte sur `purpose = decision_note` que l'appelant peut omettre. Rule : le test d'import interdit à `app.decision_note` d'importer `llm_gateway` (lecture de l'arbre d'imports), en plus du refus à l'exécution.
- **T24 — Contenu modifié après relecture (B).** AD-11 : `reviewed: true` est un champ saisi à la main ; un item modifié sans changer `content_version` garde sa relecture. Rule : le chargeur calcule un `content_sha256` ; si le `sha256` diffère de celui consigné à `reviewed_on` (`content/.reviewed.lock`), le fichier est signalé non relu.

---

## Sens des écarts par AD (pour mise à jour du socle)

- Nouveaux AD à ajouter : AD-19 (clé d'item et `dataset_id`), AD-20 (fiche d'instrument et jointure `judge_aliases`), AD-21 (cycle de vie de `run`, plafond atomique, `run` obligatoire).
- AD à resserrer : AD-4 (T6, T7), AD-5 (T2, T5, T15, T16), AD-6 (T8, T9), AD-9 (T4, T10, T11, T19, T20), AD-12 (T13, T14, T17), AD-13 (T18), AD-15 (T21), AD-18 (T12, T14).
- Question à porter à Anaël (produit) : T8 (le jeu français multi-annotateurs inclut-il les 100 étiquettes du pilote, et Anaël y est-il annotateur ?) ; le reste est technique et peut être appliqué tel quel.
