# Relecture du socle EvalDojo lot 1 — grille du bon socle et rapprochement des entrées

Socle relu : `ARCHITECTURE-SPINE.md` (draft du 2026-12-20). Entrées rapprochées : SPEC, roles-du-juge, donnees-et-formats, protocole-validation-juge, carte-outils-module-1, protocole de positionnement (sans `banque-items.md`). Lecture seule : le socle n'a pas été modifié.

**Verdict global** : le socle tient bien l'ossature (hexagone, passerelle unique, journal, plafond, import fermé, mode sans clé), mais il laisse ouverts le contrat de données partagé (colonnes des tables, valeurs de verdict, rejeux), le contrat du port `LLMClient`, l'enveloppe opérationnelle et plusieurs règles de suivi des rôles ; deux unités développées en parallèle divergeraient sur ces points.

Gravités : critique = deux stories divergent ou une règle de la spec est violée à coup sûr ; haute = divergence probable ou exigence de spec non portée ; moyenne = divergence possible ou règle partielle ; basse = précision utile.

---

## A. Grille du bon socle

### A1. Les vrais points de divergence sont-ils fixés ?

**A1-01 — critique — Deferred « format exact `ed.verdict/1` » + Modèle de données.**
Problème : les colonnes de `verdict`, `label`, `annotation`, `grade`, `llm_call`, `run`, `attempt`, `evidence`, `import_batch` ne sont pas dans le socle (l'ER donne seulement les relations). La table `verdict` est le contrat que partagent CAP-4, 5, 7, 8, 9, 10 ; le Deferred renvoie son format à « la première story d'import », alors que les stories de métriques et de visionneuse démarrent en parallèle.
Correction : fixer dans le socle la liste des colonnes de `verdict` (celles de `donnees-et-formats.md` plus `origin`, `run_id`, `batch_id`, `learner_id`, `source_key`, `replay_of`), et des colonnes minimales des autres tables ; ou imposer cette story en vague 0 avant toute autre.

**A1-02 — critique — AD-9 (doublon) × AD-7 × CAP-10.**
Problème : AD-9 refuse un doublon « même item, même juge, même `rubric_version` ». Or le test-retest (CAP-10, ≥ 3 rejeux, `opus-replay`, `gemini-decision-replay`) produit précisément plusieurs verdicts du même juge sur le même item et la même grille. De plus les verdicts du banc n'ont ni `rubric_version` ni `prompt_hash` (Deferred) : la clé d'unicité est indéfinie (NULL) et aucune clé d'instrument ne permet de regrouper les rejeux (AD-7 les exclut de toute série).
Correction : ajouter une règle de rejeu : un verdict porte `replay_index` et `replay_group` (ou `replay_of`), l'unicité est `(item, juge, rubric_version, replay_index, campagne)`, et CAP-10 regroupe par `replay_group` et non par clé d'instrument ; dire comment l'import reconnaît un rejeu.

**A1-03 — haute — Consistency Conventions « Valeurs d'étiquette » × MT-Bench, HelpSteer3, sorties invalides.**
Problème : « `true`/`false`/`undecidable` partout » ne peut pas porter MT-Bench (préférence par paires A/B/égalité, avec ou sans égalités, biais de position) ni HelpSteer3 (note −3…+3, question ouverte du choix signe ou échelle ordinale pour l'α ordinal), ni la « sortie invalide » du juge (protocole, étape 1).
Correction : définir le type de jugement du verdict (`binary`, `pairwise`, `ordinal`) avec la valeur brute conservée (note −3…+3, A/B/tie) et une valeur `invalid` ; la dérivation en signe se fait dans `domain.metrics`, jamais à l'import.

**A1-04 — haute — Ports / AD-2 : contrat du port `LLMClient` absent.**
Problème : le socle ne fixe ni synchrone/asynchrone, ni la forme de la requête et de la réponse, ni la sortie structurée (exigée du rôle B, absente de certains modèles locaux), ni le décompte des tokens d'entrée (AD-4 « tokens comptés » : API de comptage d'Anthropic et de Gemini, `tiktoken` ou estimation pour les compatibles OpenAI, local), ni les paramètres non pris en charge (`temperature`/`logprobs` de gpt-5.5, question ouverte), ni les erreurs et reprises (chaque reprise coûte), ni les arrêts normalisés. Trois adaptateurs écrits séparément divergeraient.
Correction : ajouter un AD « contrat du port LLM » : `async` ou non, `LLMRequest`/`LLMResponse` typés (system, messages, params, `max_tokens`, schéma de sortie, tokens in/out/version renvoyés), `count_tokens()` au port, capacités déclarées dans `models.yaml` (`structured_output`, `temperature`), règle de reprise (pas de reprise silencieuse, chaque tentative est une ligne de journal), suite de tests de conformité commune aux trois adaptateurs et à `FakeLLMClient`.

**A1-05 — haute — Modèle de données : entités manquantes.**
Problème : pas d'entité `JUDGE`/instrument (les juges du rôle A comme `kev-4b-q4`, `d1-3b-q4` ne sont pas des modèles de `models.yaml` ; leur fiche d'instrument, leur `judge_id` et leur calibration importée n'ont pas de table), ni `CAMPAIGN`, `RUBRIC`/grille de l'apprenant, `PASSATION`/session (un positionnement se repasse, CAP-3), `TURN` d'entretien, `CONTEST`, `ANNOTATOR`, `PACK`.
Correction : compléter l'ER avec ces entités et dire lesquelles sont écrites par `app.ingest`.

**A1-06 — haute — AD-10/AD-11/AD-12 : correction d'un item et versions de contenu.**
Problème : la réussite et le classement sont « calculés à la lecture » (AD-12) sur la bonne réponse de l'item, lue dans `content/`. Si l'item change (`content_version`), les anciennes réponses sont reclassées avec le nouveau corrigé, ou l'ancien contenu n'existe plus au runtime. La réponse porte la version mais rien ne garantit qu'elle reste lisible.
Correction : règle « un item publié est immuable par version » : le chargeur indexe toutes les versions d'un item, la réponse stocke `item_version`, et le dérivé se calcule contre cette version ; un changement de corrigé crée une nouvelle version.

**A1-07 — haute — CAP-1 × CAP-11 × AD-13 : note de la justification sans clé.**
Problème : le classement (maîtrisé/fragile) exige une justification notée 0-2 (protocole : « notée par Claude selon la grille »). Sans clé, CAP-11 veut que l'étage Comprendre fonctionne, mais AD-13 ne traite que les réponses libres de l'étage Juger. Qui note la justification d'un item F : le panel, un seul modèle, un corrigé à mots-clés, rien (classe « en attente »)? Le protocole parle d'un seul notateur, CAP-2 d'un panel de deux.
Correction : décider dans AD-12/AD-13 le mode de notation de la justification de l'étage Comprendre (panel ou corrigé précalculé) et la classe affichée sans clé (« maîtrisé/fragile » impossible : « en attente de notation »).

**A1-08 — haute — Absence de règle d'exécution d'un lancement (run).**
Problème : CAP-7 (une centaine d'appels), le panel de CAP-2, l'entretien de 10 minutes et la production des paquets durent plus qu'une requête HTTP. Rien ne dit s'ils s'exécutent dans la requête, en tâche de fond, avec quel suivi (htmx polling), ni comment reprendre un `run` interrompu : lignes `pending` orphelines, `stopped_budget` reprenable ou non, annulation. À l'hébergé il faudra un worker.
Correction : ajouter une règle : un `run` est une entité à états (`queued`, `running`, `done`, `stopped_budget`, `failed`, `cancelled`), exécutée par un exécuteur derrière un port, avec réconciliation des `pending` au démarrage ; fixer la forme (tâche de fond in-process au lot 1).

**A1-09 — moyenne — AD-4 : périmètre et comptage du plafond.**
Problème : le budget est par lancement mais l'origine de `budget_usd` (valeur par défaut, saisie, plafond global/quotidien) n'est pas dite ; les lignes `pending` comptent-elles à leur pire cas ? les reprises et les appels `error` comptent-ils ? un appel de panel (2 modèles) ou d'entretien (n tours) a-t-il un budget par tentative, par entretien ?
Correction : préciser que `dépensé` = coût des lignes `ok`/`error` + pire cas des lignes `pending`, que les reprises sont des appels, et fixer l'unité de budget par cas d'usage (`config/budgets.yaml`) avec un plafond global journalier facultatif.

**A1-10 — moyenne — AD-5 : `rubric_version` de la grille de l'apprenant (CAP-7).**
Problème : AD-7 exige `rubric_version` pour toute série ; pour la grille libre de l'apprenant, la version n'a pas d'origine. De même, `prompt_hash` couvre `params` : dire si `max_tokens` en fait partie (il change le hash sans changer l'instrument).
Correction : `rubric_version` d'une grille d'apprenant = `sha256` de son texte normalisé ; lister les `params` inclus dans le hash.

**A1-11 — moyenne — Convention « Argent » et « Dates » × SQLite.**
Problème : SQLite n'a pas de type décimal ni de type date à fuseau ; `Decimal` en `Numeric` y devient un flottant (avec avertissement), et les dates reviennent naïves. Deux stories feraient deux représentations.
Correction : stocker l'argent en entier de micro-USD (ou texte décimal) et les dates en `DateTime(timezone=True)` via un type SQLAlchemy commun défini une fois dans `adapters.db`.

**A1-12 — moyenne — Ports : `Store` et frontière de transaction.**
Problème : `Store` (dépôts) est nommé sans contrat, ni unité de travail (qui valide la transaction ? `ingest` doit être atomique par lot, `llm_call` doit être écrit même si le cas d'usage échoue).
Correction : fixer une `UnitOfWork` au port `Store` : une transaction par lot d'import, une transaction indépendante et immédiate pour chaque ligne `llm_call`.

**A1-13 — moyenne — Stack : briques absentes.**
Problème : le contenu est « YAML/Markdown » et la configuration en YAML, mais ni lecteur YAML (PyYAML/ruamel), ni moteur Markdown, ni rendu des formules ne figurent à la pile ; chaque story en choisirait un. `uv.lock` et la règle de pin ne sont pas mentionnés.
Correction : ajouter les bibliothèques (YAML, Markdown) à la pile et poser `uv.lock` versionné comme source des versions.

**A1-14 — moyenne — Sécurité locale non traitée.**
Problème : une application qui détient des clés payantes sur `127.0.0.1` est exposée au CSRF et au DNS rebinding depuis une page web du navigateur ; Jinja doit échapper les sorties de LLM, les prompts et les fichiers importés ; rien n'interdit `|safe` ni n'impose de vérifier l'en-tête `Host`.
Correction : règle : autoescape actif, `|safe` interdit sur tout contenu importé ou généré, jeton CSRF sur les `POST`, en-tête `Host` limité à `127.0.0.1`/`localhost`, aucune clé jamais rendue dans une page.

### A2. Chaque AD a-t-il une Rule qui empêche la divergence ?

**A2-01 — haute — AD-3 : le modèle du rôle A et le suivi n'ont pas de règle.**
Problème : `roles` n'admet que B, C, D. Les juges du rôle A n'ont pas de fiche ; un juge retiré (ex. `gpt-4.1-mini`, 2027-04-14) ou dont la version change doit sortir des listes B et C mais garder ses verdicts au rôle A comme cas de dérive. Le socle donne `status` sans énumération ni transition, et la règle de relecture à chaque campagne manque.
Correction : énumérer `status` (`candidate`, `active`, `retired`), imposer qu'un `retired` reste lisible et que ses verdicts conservent `origin`, interdire sa sélection aux rôles B, C, D ; relire la liste à chaque import de campagne (message dans le rapport d'import).

**A2-02 — haute — AD-3 × CAP-14 : deux sources de vérité pour la calibration et les seuils.**
Problème : `calibration` et `grading.yaml` (`provisional`) sont des fichiers versionnés, modifiés par commit ; mais CAP-14 veut que l'application « mette à jour la fiche d'instrument du correcteur » et lève le caractère provisoire à l'issue d'un exercice d'apprenant. Soit l'application écrit dans un fichier versionné (contraire à AD-10), soit la calibration vit en base (contraire à AD-3).
Correction : ajouter une table `instrument_calibration` alimentée par la preuve de validation (AD-18) ; `models.yaml` ne porte que l'identité ; la fiche affichée = YAML + dernière calibration validée ; `provisional` se déduit de l'existence d'une validation, pas d'un drapeau édité.

**A2-03 — haute — AD-12 : règle du panel incomplète.**
Problème : « deux familles différentes » n'est pas vérifié au démarrage (contrairement au rôle C daté d'AD-3) ; l'indisponibilité d'un seul des deux modèles (une seule clé présente) n'est pas traitée ; le repli MiMo comme second avis n'a pas de règle d'emploi (remplace-t-il un membre ? départage-t-il un « non tranché » ?).
Correction : valider au démarrage deux familles distinctes pour le panel, rendre « en attente de notation » si l'un des deux est indisponible, et dire que le repli ne remplace un membre que par modification du fichier, jamais en cours d'item.

**A2-04 — moyenne — AD-6 : le propriétaire unique ne couvre pas `grade` ni les notes confirmées d'Anaël.**
Problème : AD-6 couvre `verdict`, `label`, `annotation`, mais le jeu d'essai de CAP-14 (réponses libres notées avec confirmation d'Anaël) n'a pas de table ni de propriétaire. Les notes confirmées sont-elles des `label`, des `grade` d'un humain ?
Correction : étendre AD-6 à un propriétaire de `grade` humain et de `gold_set` avec `grader_kind` (`llm`, `human`), et dire que la confirmation d'Anaël est une ligne `grade` humaine distincte.

**A2-05 — moyenne — AD-7 : ne s'applique pas à CAP-3 ni au correcteur.**
Problème : AD-7 lie CAP-4, 5, 10, 14, mais CAP-3 compare un profil avant/après le module : si le correcteur change entre les deux passations (modèle, `prompt_hash`, `rubric_version`), la comparaison traverse un changement d'instrument, interdit par la spec.
Correction : lier AD-7 à CAP-3 et afficher « non comparable » si les clés d'instrument des notes diffèrent entre les deux passations.

**A2-06 — moyenne — AD-17 : l'interdiction repose sur un paramètre.**
Problème : la passerelle refuse `purpose = decision_note`, mais une story qui appelle la passerelle avec un autre `purpose` contourne l'interdit.
Correction : table d'autorisation `purpose → rôles et cas d'usage` dans la passerelle, avec refus de tout `purpose` inconnu, et test qui échoue si un module de `app.decision_note` importe la passerelle.

**A2-07 — moyenne — AD-18 : « version des règles » indéfinie.**
Problème : l'instantané porte « version des règles » sans dire ce que c'est.
Correction : définir `rules_version` = hash de `grading.yaml` + version du paquet `evaldojo` + clé d'instrument du correcteur.

**A2-08 — moyenne — AD-14 : un indicateur, une fonction, mais pas les déclarations préalables.**
Problème : les fonctions du domaine ne prennent pas explicitement la règle déclarée du protocole (étape 1 : traitement des sorties invalides et des indécidables, égalités MT-Bench avec ou sans, 63 % contre 81 %) ni les seuils d'α (0,800 / 0,667) et de l'alt-test (ω ≥ 0,5 ; ε 0,15).
Correction : un objet `MetricPolicy` (égalités, indécidables, invalides) passé explicitement à chaque fonction, et les constantes de seuil dans `config/metrics.yaml`.

**A2-09 — moyenne — AD-15 : définition du bruit.**
Problème : `noise` est fixé pour CAP-10 mais pas sa définition (écart-type des rejeux ? amplitude ? borne d'un IC ?) ni sa clé de regroupement.
Correction : définir `noise` dans `domain.metrics` (une fonction), avec le nombre minimal de rejeux (3) ; en deçà, `noise` est inconnu et `delta.html` répond « non interprétable ».

**A2-10 — basse — AD-1 : test d'import.**
Problème : `TID251` interdit des API précises, non des imports de couche ; le choix « ou test dédié » laisse deux méthodes.
Correction : imposer un seul test d'architecture (`import-linter` ou test AST) et nommer le fichier de test.

### A3. Le Deferred peut-il laisser deux unités diverger ?

**A3-01 — critique — Deferred « Format exact des paquets `ed.verdict/1` et de `ed.annotation/1` ».** Voir A1-01 : repoussé à une story qui ne précède pas nécessairement les autres.

**A3-02 — haute — Deferred « Paramètres réels de gpt-5.5 ».** Le contrat `LLMRequest` dépend de la présence de `temperature`/`logprobs` ; deux adaptateurs décideraient seuls. Correction : le port déclare les paramètres comme optionnels par capacité de modèle, et le correcteur reste « non figé » (`status: candidate`) tant que l'appel de test n'a pas eu lieu.

**A3-03 — moyenne — Deferred « Champs manquants côté banc ».** Les verdicts du banc sans `prompt_hash`, sans `rubric_version`, sans modèle daté n'entrent dans aucune série ; la forme de « absent » dans `absent.html` est fixée mais pas la liste des champs du `qb.judgment/1` réel. Correction : joindre en annexe du socle le relevé des champs réels de chaque schéma `qb.*` (ou le stocker en échantillon de test), pour que l'analyseur ne soit pas écrit à l'aveugle.

**A3-04 — moyenne — Deferred « Étape hébergée ».** Il couvre conteneur, Postgres, OIDC, résidence ; il laisse hors portée les décisions qui touchent déjà le code du lot 1 : migrations Alembic compatibles SQLite et Postgres (le mode batch de SQLite), exécution des `run` par un worker, stockage des fichiers `content/` et `packs/`, clés de l'apprenant. Correction : ajouter à AD-16 la règle « migrations écrites dialecte-neutres » et « un `run` n'est jamais exécuté dans un processus lié à la requête » (voir A1-08).

### A4. Couverture CAP-1 à CAP-14

Toutes les capacités sont reliées dans la carte, mais certaines liaisons sont insuffisantes :

**A4-01 — haute — CAP-3 : le moteur adaptatif n'a aucun AD.** La carte renvoie à AD-11, AD-12, AD-18 ; aucune règle ne décide l'aiguillage, les branches, le rattrapage, l'ordre alterné des thèmes, l'auto-évaluation 1-4, ni l'invariant « corrigé donné à la fin seulement ». Correction : AD « parcours de passation » avec une machine à états de la passation (`self_assessment` → `routing` → `branch` → `open_scenarios` → `debrief`), rendue par `domain.pedagogy.adaptive`, testée.

**A4-02 — haute — CAP-2 : « répond librement avant de voir les options ».** C'est un invariant serveur, non porté : si la page reçoit les options avant la réponse libre, un client contourne l'ordre. Correction : le serveur n'envoie les options qu'après enregistrement de la réponse libre (`attempt.stage`), et ne renvoie jamais corrigé ni bonne option avant la fin de la passation.

**A4-03 — haute — CAP-14 : jeu d'essai historique.** Il faut importer les réponses libres de la passation du 2026-10-20 (et son profil, pour la comparabilité de CAP-3) : aucun schéma d'import ni propriétaire (`ed.attempt/1` ?) n'existe. Correction : ajouter un schéma d'import `ed.gold_set/1` (ou `ed.passation/1`) à AD-9, et dire où vit le profil de référence.

**A4-04 — moyenne — CAP-13 : règle de validation du module.** Les trois conditions (items moyens/difficiles ≥ 1,5 ; aucune erreur à confiance 3 ; note déposée) n'ont pas de fonction nommée, ni de périmètre (dernière tentative ? toutes ?). AD-12 ne couvre que la réussite d'un item. Correction : ajouter `domain.pedagogy.module_validation()` à AD-12 et fixer qu'on évalue la dernière tentative de chaque item.

**A4-05 — moyenne — CAP-13 : entretien.** Pas d'entité de tours (`INTERVIEW` ↔ `TURN`), pas de minuteur de 10 minutes, ni de règle « D ne note pas ». Correction : AD « entretien » : transcription en lignes `turn`, durée bornée côté serveur, rôle D sans écriture de `grade`.

**A4-06 — moyenne — CAP-9 : union des étiquettes de référence.** Les étiquettes d'Anaël viennent de `label` (qb.label), celles des autres annotateurs de `annotation` ; α et alt-test nécessitent une matrice unique, et `blind` doit trancher quelles annotations entrent. Correction : vue de domaine `human_reference(item)` qui unifie les deux tables et filtre par `blind` ; l'α se calcule dessus.

### A5. Dimensions : décidée, reportée ou ouverte ?

| Dimension | État dans le socle | Constat |
| --- | --- | --- |
| Déploiement local | Décidé (`uv run evaldojo serve`, 127.0.0.1) | Suffisant, mais sans démarrage assisté (Windows : `llama-server`, Ollama) |
| Hébergé | Reporté (Deferred) | Voir A3-04 pour les décisions qui ne sont pas reportables |
| Environnements | Non traité | Aucun profil dev/test/local-démo (précalculé sans clé), nom du fichier `.env`, répertoire de données |
| Sauvegarde de la base locale | **Absente** | Voir A5-01 |
| Migrations | Outil nommé (Alembic) | Voir A5-02 |
| Exploitation (logs, santé, intégrité) | Partiel (logs JSON) | Voir A5-03 |
| Intégration continue et qualité | Absente | Voir A5-04 |
| Confidentialité des données de l'apprenant | Non traité | Voir A5-05 |

**A5-01 — haute — Sauvegarde et export de l'état (AD-10, AD-18).**
Problème : la base SQLite contient toutes les preuves de portfolio, les passations et l'historique de la validation du correcteur ; un fichier perdu ou corrompu supprime tout (l'export AD-18 ne couvre que les preuves, pas les réponses ni le journal). Aucun emplacement, ni sauvegarde, ni WAL, ni sauvegarde avant migration.
Correction : AD « exploitation locale » : répertoire de données configurable (`EVALDOJO_DATA_DIR`), SQLite en WAL, commande `evaldojo backup` (copie par l'API de sauvegarde SQLite) et sauvegarde automatique avant chaque migration, plus export complet de l'état.

**A5-02 — haute — Migrations Alembic : qui les exécute, quand ?**
Problème : le socle ne dit pas si `serve` migre au démarrage, si une commande dédiée existe, ni la politique de retour arrière ; deux stories qui ajoutent une table produiraient deux têtes de révision.
Correction : règle : `evaldojo serve` refuse de démarrer si la base n'est pas à la tête, `evaldojo migrate` est la seule voie ; une seule branche de révision ; test CI qui vérifie une seule tête et la montée depuis une base vide.

**A5-03 — moyenne — Exploitation.**
Problème : emplacement et rotation des journaux, point de santé, comportement si le port est pris, contrôle d'intégrité de la base, journalisation des clés absentes.
Correction : ajouter à la convention « Journalisation » le chemin des journaux sous `EVALDOJO_DATA_DIR`, une route `/health`, et le message de démarrage listant les modèles disponibles (sans clés).

**A5-04 — moyenne — CI et qualité.**
Problème : `pytest` et `ruff` sont listés, mais pas la porte de CI (ruff, tests, test d'architecture AD-1, tête Alembic unique), ni la couverture des valeurs de référence d'AD-14.
Correction : fixer le job de CI minimal sur les trois systèmes et le contrôle rapide du dépôt.

**A5-05 — moyenne — Confidentialité.**
Problème : les réponses libres de l'apprenant partent chez des fournisseurs tiers ; les annotateurs sont pseudonymisés ; rien ne rend l'envoi visible ou n'impose de ne pas envoyer d'identifiants personnels.
Correction : règle : aucune donnée d'identité dans une requête LLM, avertissement affiché au premier envoi d'une réponse libre, annotateurs enregistrés par pseudonyme seulement.

---

## B. Rapprochement des entrées avec le socle

Chaque ligne : exigence discrète des entrées, qui contraint l'architecture, et son état dans le socle.

### B1. roles-du-juge.md

**B1-01 — haute — Rôle D d'une autre famille que l'auteur du cas.** « Opus 5.5 ou gpt-5.5, d'une autre famille que le modèle qui a préparé le cas » : le socle ne la porte nulle part (AD-3 admet D, AD-12 ne parle que du panel C). Il faut que la préparation d'un cas soit tracée (`prepared_by_model`, `family`) et que l'entretien refuse un D de même famille. Correction : champ `prepared_by` obligatoire dans le contenu du cas d'entretien (AD-11), contrôle dans `app.interview` au lancement.

**B1-02 — haute — Un juge retiré reste au rôle A.** Voir A2-01 : non porté (aucune transition de statut ni conservation des verdicts comme cas de dérive).

**B1-03 — haute — Suivi à chaque campagne et entrée en B/C par décision consignée.** AD-3 dit « modification du fichier commitée » mais rien sur la relecture à chaque campagne, ni sur la décision consignée (qui, quand, pourquoi). Correction : champ `decision_ref` (date, motif) obligatoire dans `models.yaml` pour tout rôle B ou C, et rapport d'import qui liste les juges des rôles B et C absents de la campagne.

**B1-04 — moyenne — La calibration du banc ne valide pas le correcteur.** « Le correcteur n'est pas choisi sur la calibration du banc » : `calibration` d'AD-3 ne distingue pas une calibration du banc (critères fermés de rédaction) d'une calibration sur la tâche du correcteur. Correction : champ `calibration.task` ; la fiche du correcteur n'affiche une calibration que si `task = corrector`, sinon « non mesuré ».

**B1-05 — moyenne — Fiche d'instrument avant le lancement (CAP-7).** La règle d'affichage préalable n'est pas un invariant : un lancement peut être déclenché sans fiche. Correction : le cas d'usage `judge_exercise` refuse un lancement dont la fiche n'a pas été affichée dans la même session.

**B1-06 — moyenne — Auto-préférence : juge d'une autre famille que le générateur** (protocole, étape 6, rappelé par roles). Non porté pour CAP-7 : l'apprenant lancerait un juge sur des sorties du même modèle sans alerte. Correction : le verdict stocke `generator_family` quand il est connu et la visionneuse signale la même famille.

**B1-07 — basse — Rôle B « sortie structurée ».** Pas de capacité déclarée dans `models.yaml` (voir A1-04).

### B2. donnees-et-formats.md

**B2-01 — haute — Valeurs d'étiquette, MT-Bench, HelpSteer3.** Voir A1-03.

**B2-02 — haute — Champs du verdict.** `judge_id`, `provider`, `date`, `prompt`, `output`, `rationale`, `campaign_id`, `bench_commit` ne figurent que dans la spec ; le socle ne les confirme pas comme colonnes (voir A1-01).

**B2-03 — moyenne — Demande au banc.** Le socle reporte les champs manquants au banc mais ne porte pas, comme exigence d'import, les conditions de la demande validée (≥ 30 réponses fausses ; sous-ensemble de 60 critères à ≥ 3 annotateurs ; rejeux). Correction : l'import émet un avertissement de conformité au protocole (≥ 30/≥ 30, ≥ 3 annotateurs, ≥ 3 rejeux) plutôt qu'un refus.

**B2-04 — moyenne — Licence et attribution (CC-BY-4.0).** AD-10 exige la licence dans le manifeste ; l'obligation d'attribution à l'affichage n'est pas posée. Correction : tout écran qui montre des données d'un paquet affiche l'attribution portée par son manifeste ; un paquet sans `attribution` est refusé.

**B2-05 — moyenne — Règle d'import d'une annotation.** `blind`, `critique` facultative au lot 1 et obligatoire en open coding (modules 2 et 6), `annotated_at` en date ISO, `undecidable` : AD-9 liste le schéma mais pas la règle de version (`ed.annotation/1` accepte une critique vide ; l'open coding demandera `/2` ou une règle contextuelle). Correction : dire que l'obligation de critique est une règle du module, non du schéma, et que `blind` est conservé.

**B2-06 — moyenne — Jeu français de 60 critères.** Constitution (30 vrais, 30 faux par consensus des juges, annotation à l'aveugle) : le socle ne dit pas comment l'application sait qu'un jeu est qualifié pour l'α (minimum 3 annotateurs, 50 items pour l'alt-test). Correction : `human_reference` expose `n_annotators` et `n_items`, et CAP-9 affiche « alt-test indisponible » sous les seuils.

**B2-07 — basse — Faits du pilote.** AD-14 teste 88 %, κ nul, Wilson 12/12 ≈ 76 % ; manquent le Newcombe (≈ −2 à +16 points pour l'écart de Gemini Decision 2) et le fait « un désaccord = 2 points » dans la liste des valeurs figées.

### B3. protocole-validation-juge.md

**B3-01 — haute — Ancien et nouveau juge en parallèle avant bascule (étape 8).** Aucune règle : une bascule de juge doit exiger des verdicts appariés sur les mêmes items avec les deux clés d'instrument avant de changer le `status`. Correction : AD « bascule d'instrument » : le passage d'un juge en `active` exige un lot de verdicts appariés (même items, même campagne) importé, et l'écran de bascule compare les deux.

**B3-02 — haute — Déclarer avant de calculer (étape 1) ; grille réglée sur un jeu de développement puis testée une seule fois (étape 9).** Pour CAP-14, rien n'enregistre la déclaration préalable (unité, étiquettes, traitement des invalides et indécidables, règle de décision) avant les calculs, ni ne verrouille le jeu de test après un seul passage. Correction : entité `validation_protocol` immuable (déclaration horodatée avant tout calcul) et partition `dev`/`test` du jeu d'essai, le jeu `test` ne pouvant être évalué qu'une fois par version de grille.

**B3-03 — moyenne — Taille et tirage stratifié (étape 4).** ≥ 30 positifs et ≥ 30 négatifs : non vérifié par le socle. Correction : `domain.metrics` renvoie un avertissement de puissance sous le seuil.

**B3-04 — moyenne — Biais (étape 6).** Biais de position et de longueur pour un juge par paires, auto-préférence, écart entre groupes : seul l'écart entre groupes (AD-15) est porté. Correction : ajouter `position_bias`, `length_bias` à AD-14 pour les verdicts de type `pairwise`.

**B3-05 — moyenne — Stabilité : au moins 3 rejeux (étape 7).** Non portée (voir A1-02 et A2-09).

**B3-06 — basse — « Le harnais fait partie de l'instrument ».** AD-7 couvre le modèle, le prompt et la grille ; le harnais (analyse de la sortie, paramètres, reprises) n'est pas dans la clé. Correction : inclure `params` dans la clé d'instrument ou ajouter un `harness_version`.

**B3-07 — moyenne — Note de décision : forme imposée.** AD-17 interdit l'aide du LLM mais ne porte pas la structure imposée (un seuil par type d'erreur sur la borne basse de l'intervalle ; un test d'écart entre groupes ; une stabilité mesurée) ni l'obligation de traiter les faits du pilote. Correction : un schéma de note (`decision_note/1`) dont la validation vérifie la présence des trois éléments sans suggérer de valeur, et une liste de faits du pilote à cocher comme traités.

**B3-08 — basse — Seuils du banc « en vigueur ».** Les valeurs 0,95 et 5 points ne sont stockées nulle part. Correction : `config/bench_thresholds.yaml` avec `in_force_since` et `superseded_by`.

### B4. carte-outils-module-1.md

**B4-01 — basse — Gabarit de carte.** Les champs (Geste, Outil + lien, « ce qu'il calcule vraiment », État daté, mini-exercice) et la relecture à chaque vague de veille ne sont pas dans AD-11 : le chargeur de contenu ne valide pas le gabarit ni la date du relevé. Correction : schéma Pydantic de `tool_card` avec `surveyed_on` obligatoire, affiché à l'écran.

**B4-02 — basse — Valeurs attendues de l'exercice.** Couvert par AD-14 ; manque la valeur τ-b = φ (point de cours) comme test.

**B4-03 — basse — Aucun outil du marché intégré.** Aucune règle ne l'interdit dans la pile (LangSmith, Kiln, Ragas, DeepEval, promptfoo, Inspect, Langfuse). Correction : ajouter une ligne « dépendances interdites » à AD-2 et un test de lockfile.

### B5. protocole.md (positionnement)

**B5-01 — moyenne — Contestation consignée.** « Anaël peut contester une note ; la contestation est consignée » : ni table, ni règle sur l'effet (la note contestée est-elle remplacée, doublée par une note humaine ?). Correction : entité `grade_contest` en ajout seul liée à `grade`, le dérivé de lecture (AD-12) prenant la dernière note humaine si elle existe, et la preuve (AD-18) conservant les deux.

**B5-02 — haute — Items M/D : réponse libre d'abord, puis options ; F en QCM simple ; pas de correction avant la fin.** Voir A4-02 ; le déroulé adaptatif est sans AD (A4-01).

**B5-03 — moyenne — Règle de classement.** La table des quatre classes (maîtrisé : bonne réponse, justification 2/2, confiance ≥ 2 ; fragile ; lacune ; idée fausse) est censée vivre dans `domain.pedagogy` ; le socle ne dit pas que les seuils de confiance et la note de justification sont lus dans `config/grading.yaml` et non codés en dur, ni comment « Je ne sais pas » est stocké (choix nul, jamais une valeur par défaut).

**B5-04 — basse — Pas de score total.** Contrainte de CAP-1 non portée : aucune fonction d'agrégation ne doit exister dans `domain.pedagogy`. Correction : l'écrire en règle d'AD-12.

**B5-05 — basse — Restitution : calibration auto-évaluation/niveau mesuré, liste des idées fausses avec correction.** Données à stocker (auto-évaluation 1-4 par thème) : l'entité de passation manque (A1-05).

**B5-06 — basse — Banque d'items versionnée, items à relire.** AD-11 couvre la relecture ; la visibilité des corrigés dans un dépôt public est en Deferred, ce qui est cohérent.

---

## Synthèse chiffrée

- Critique : 3 (A1-01, A1-02, A3-01 qui renvoie à A1-01).
- Haute : 21.
- Moyenne : 42.
- Basse : 12.

Les liens croisés (même constat vu dans plusieurs sections) sont signalés par renvoi ; en dédoublonnant, une trentaine de corrections distinctes suffisent.
