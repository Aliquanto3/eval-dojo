# D1, tour 3, digest 1 : jeux multi-annotateurs (vérification par les données)

Consulté le 2026-10-20. Base API : `B=https://datasets-server.huggingface.co`.
Classes : **donnée** (interrogée directement), **primaire** (fiche ou article des auteurs), **secondaire**.

## Constats

### 1. HelpSteer3 (nvidia/HelpSteer3, config `preference`)

- **Schéma.** Le champ langue s'appelle `language`. Le champ domaine s'appelle `domain`, avec les valeurs `multilingual`, `general`, `stem` et `code`. La note globale est `overall_preference` (int64). Les notes individuelles sont dans `individual_preference`, une liste d'objets `{score: int64, reasoning, feedback1, feedback2}`. Chaque note individuelle est donc accompagnée de la justification de l'annotateur et d'un retour sur chaque réponse.
  Source : `GET $B/info?dataset=nvidia/HelpSteer3&config=preference`. Éditeur : NVIDIA / Hugging Face. Révision du dépôt `f6d145777bcbde96137596340fab89793acd1031`. Confiance haute. Classe : donnée.
- **Tailles.** La config compte 38 459 items en train et 2 017 en validation. Le domaine `multilingual` compte 7 660 items en train et 403 en validation, soit 8 063 au total, ce qui confirme le chiffre des tours précédents.
  Source : `/info` et `GET $B/statistics?dataset=nvidia/HelpSteer3&config=preference&split=train` (puis `split=validation`). Confiance haute. Classe : donnée.
- **Français : 818 items au total**, 790 en train et 28 en validation. Cela fait 10,1 % de 8 063, ce qui concorde avec l'article. Le compte de 790 en train est confirmé par un second endpoint : `GET $B/filter?dataset=nvidia/HelpSteer3&config=preference&split=train&where="language"='french'&length=1` renvoie `num_rows_total: 790`. Le jeu contient aussi 22 autres langues naturelles ou de programmation, dont l'allemand (462+34), l'espagnol (778+36) et l'italien (407+16).
  Source : `/statistics` sur train et validation. Confiance haute. Classe : donnée.
- **Nombre de notes par item.** D'après `/statistics`, la longueur de la liste `individual_preference` va de 1 à 3, avec une moyenne de 2,956 en train et 2,950 en validation. L'histogramme met 485 items de train et 26 de validation dans le bac [1,2). Environ 1,3 % des items ont donc une seule note : il faudra les filtrer avant de calculer un accord. Le chiffre de 3 notes par item n'est pas universel.
  Confiance haute sur les valeurs. L'interprétation est moyenne, car le dernier bac de l'histogramme [2,3] regroupe 2 et 3 notes. Classe : donnée.
- **Échelle.** `overall_preference` va de -3 à +3, avec une médiane de 0 et un écart-type de 1,95. L'histogramme du train montre peu de valeurs autour de 0. L'échelle de `individual_preference.score` n'est pas statistiquée séparément par l'API. Par construction, elle est probablement la même (-3 à +3), mais cela n'a pas été vérifié ligne à ligne.
  Confiance haute pour `overall_preference`, moyenne pour `score`. Classe : donnée.
- **Exemple de ligne française : non obtenu.** L'endpoint `/filter` sur validation a répondu cinq fois « the dataset index is loading » ou « Authentication check … failed or timed out ». L'index était en reconstruction côté HF ce jour-là.

### 2. compar:IA (ministère de la Culture)

- **Dépôts.** Les dépôts HF `ministere-culture/comparia-votes`, `-reactions` et `-conversations` existent, ainsi que `comparia-fr-arena`. La licence déclarée est `etalab-2.0`. L'accès est `gated: "auto"` : il faut un compte et l'acceptation des conditions, et l'API datasets-server refuse l'accès sans authentification.
  Sources : `GET https://huggingface.co/api/datasets/ministere-culture/comparia-votes` (idem pour `-reactions`) et `https://huggingface.co/api/datasets?author=ministere-culture`. Confiance haute. Classe : donnée.
- **Colonnes des votes.** Les colonnes sont `id`, `conversation_pair_id`, `session_hash` et `visitor_id` (identifiant utilisateur anonymisé). La taille est de 100 000 à 1 million de lignes en parquet (2,52 Go). La licence Etalab 2.0 vaut « sous réserve de réclamations de tiers » sur les sorties des modèles.
  Source : fiche HF https://huggingface.co/datasets/ministere-culture/comparia-votes. Confiance moyenne : seule la partie publique de la fiche a été lue. Classe : primaire.
- **Collecte : un seul vote par paire, sans multi-annotation.** L'utilisateur saisit lui-même son prompt (« Users begin by entering a prompt »). Les suggestions servent dans moins de 6 % des cas. Il voit ensuite deux réponses anonymes et donne un retour facultatif : réactions par message ou vote sur la conversation. L'article ne décrit aucun accord inter-annotateurs ni plusieurs évaluateurs par item. Par construction, une paire de conversations appartient à l'utilisateur qui l'a générée. Même avec un `visitor_id` disponible, ce jeu ne permet donc pas de calculer un kappa ou un alpha. Les réactions par message (pouce et étiquettes « utile », « complet », « incorrect », « superficiel »…) viennent elles aussi du seul auteur de la conversation.
  Source : Termignon, Zilinskas, Pélissier et al., « compar:IA: The French Government's LLM arena… », arXiv:2602.06669, 2026-02-06, https://arxiv.org/html/2602.06669. Confiance haute pour le flux de collecte. L'absence de votes multiples est déduite du flux, elle n'est pas écrite noir sur blanc : confiance moyenne. Classe : primaire.
- **Conditions d'usage.** Les trois jeux sont sous Etalab 2.0. Les réponses des modèles propriétaires et de certains modèles ouverts sont réservées à l'analyse et à l'évaluation, sans entraînement ni fine-tuning. Selon l'article, les copies sur data.gouv.fr ne sont pas soumises à une demande d'accès. Volumes : plus de 600 000 prompts, dont 89 % en français, et 250 000 votes.
  Source : même article. Confiance moyenne : la lecture est passée par un extracteur. Classe : primaire.

### 3. MT-Bench human judgments (lmsys/mt_bench_human_judgments)

- **Licence et volume.** Licence CC-BY-4.0, jeu non soumis à demande d'accès. Le split `human` compte 3 355 lignes jugées par 65 juges distincts. Les champs sont `question_id`, `model_a`, `model_b`, `winner` (`model_a`, `model_b` ou `tie`), `judge` et `turn`. Le split `gpt4_pair` en compte 2 400.
  Sources : `GET https://huggingface.co/api/datasets/lmsys/mt_bench_human_judgments` et `$B/info?dataset=lmsys/mt_bench_human_judgments`. Confiance haute. Classe : donnée.
- **Paires multi-juges (calcul fait sur le parquet de 650 Ko).** Une paire est définie par la question, les deux modèles sans ordre et le tour. On compte **1 814 paires distinctes, dont 960 jugées par au moins 2 juges et 400 par au moins 3**. Répartition par nombre de juges : 1 → 854, 2 → 560, 3 → 271, 4 → 92, 5 → 25, 6 → 10, 7 → 2. Les paires multi-juges couvrent 2 500 lignes et les 80 questions, et se répartissent entre les tours 1 et 2 (1 262 et 1 238 lignes). Résultats des jugements : 1 293 pour A, 1 282 pour B, 780 égalités. Attention : pour comparer les votes, il faut réaligner `winner` quand A et B sont inversés.
  Source : `$B/parquet?dataset=lmsys/mt_bench_human_judgments` → `.../refs%2Fconvert%2Fparquet/default/human/0000.parquet`, analysé avec pandas. Confiance haute. Classe : donnée.

### 4. Autres jeux, sources primaires

- **JudgeBench.** Ses labels viennent de la justesse objective : des jeux difficiles sont convertis en paires « with preference labels reflecting objective correctness ». Il n'y a pas d'annotateurs humains multiples. Licence MIT sur HF (`ScalerLab/JudgeBench`).
  Source : Tan et al., arXiv:2410.12784, 2024-10-16 (v2 2025-04-05), et `huggingface.co/api/datasets/ScalerLab/JudgeBench`. Confiance haute. Classe : primaire et donnée.
- **RewardBench.** Il est fait de trios prompt / choisi / rejeté avec des « subtle, but verifiable reasons », soit une seule étiquette par paire. L'abstract ne dit rien d'annotations multiples. Licence ODC-BY sur HF (`allenai/reward-bench`).
  Source : Lambert et al., arXiv:2403.13787, 2024-03-20. Confiance moyenne : le mode d'étiquetage détaillé n'a pas été lu. Classe : primaire.
- **LLMBar.** Les 419 paires ont été curées à la main par les auteurs. Un accord humain est publié : 80 instances étiquetées par 2 annotateurs experts, des auteurs qui n'avaient pas participé à la curation, avec **94 %** d'accord (90 % sur Natural, 18 sur 20 ; 95 % sur Adversarial, 57 sur 60). Les notes individuelles de cet échantillon ne sont pas signalées comme publiées. Licence MIT sur HF.
  Source : Zeng et al., arXiv:2310.07641, https://arxiv.org/html/2310.07641. Confiance haute. Classe : primaire.
- **TopicalChat-USR.** Le fichier `tc_usr_data.json` (318 Ko, http://shikib.com/tc_usr_data.json) contient 60 contextes × 6 réponses, soit 360 réponses. Les **3 notes individuelles** par réponse sont publiées sous forme de listes pour 6 critères : `Understandable`, `Natural`, `Maintains Context`, `Engaging`, `Uses Knowledge` et `Overall`. Exemple : `Overall: [5,5,4]`. Les « modèles » sont des Transformers de 2020 et des réponses humaines, pas des LLM récents. Aucune licence n'est indiquée pour les données : la page http://shikib.com/usr n'en mentionne pas, et la licence Apache-2.0 du dépôt GitHub `Shikib/usr` couvre le code.
  Confiance haute pour la structure, licence des données non vérifiée. Classe : donnée.
- **HANNA.** Le dépôt `dig-team/hanna-benchmark-asg` est sous licence MIT (API GitHub). `hanna_stories_annotations.csv` compte 3 168 lignes, soit 1 056 histoires × 3 évaluateurs. Il contient une note par critère (Relevance, Coherence, Empathy, Surprise, Engagement, Complexity), avec `Worker ID` (mTurk) et le temps de travail. Les histoires viennent de 10 systèmes, en majorité pré-LLM : BertGeneration, GPT-2 et autres, plus des humains. Le dépôt fournit aussi les notes de 4 LLM (Beluga-13B, Llama-13B, Mistral-7B, ChatGPT), ce qui permet une validation de juge toute prête. Les notes individuelles sont confirmées par l'en-tête du CSV.
  Sources : `https://api.github.com/repos/dig-team/hanna-benchmark-asg`, README et CSV bruts (TACL 2024, doi 10.1162/tacl_a_00689). Confiance haute. Classe : donnée et primaire.

### 5. Français

- **Merx, Vylomova et Kurniawan, arXiv:2410.03182 (2024).** Des LLM génèrent des exemples bilingues (français, indonésien, tétoum) évalués par plusieurs évaluateurs : 600 notes sur les critères GDEX. Les auteurs rapportent un accord inter-annotateurs faible. Le nombre d'évaluateurs, l'alpha propre au français et la publication des notes ne sont pas visibles sur la page arXiv.
  Source : https://arxiv.org/abs/2410.03182. Confiance basse sur l'utilité du jeu. Classe : primaire.
- **MT-Bench French (`bofenghuang/mt-bench-french`).** Le juge est un LLM (GPT-4o), sans notes humaines.
  Source : extrait de recherche web sur la fiche HF. Confiance moyenne. Classe : secondaire.
- **ToxiFrench (arXiv:2508.11281) et QFrBLiMP (arXiv:2509.25664).** ToxiFrench classe des commentaires (2 annotateurs sur 500 items, environ 90 % d'accord). QFrBLiMP porte sur des paires minimales grammaticales. Aucun des deux ne contient de sorties de LLM notées.
  Source : extraits de recherche web, articles non lus. Confiance basse. Classe : secondaire.

## Pistes

- **Choix recommandé par les données : HelpSteer3, filtre `language == 'french'`.** On obtient 818 items. Il faut écarter ceux qui ont moins de 2 notes, ce qui en laisse environ 800, chacun avec 3 notes de -3 à +3 et leurs justifications. Licence CC-BY-4.0. Limite à signaler en formation : NVIDIA ne publie que les 3 notes les plus concordantes parmi 3 à 5, donc l'accord calculé est **gonflé** et ne constitue pas un vrai plafond humain.
- **Complément anglais au protocole « brut » : MT-Bench human.** Il offre 960 paires avec au moins 2 juges, et 400 avec au moins 3. Licence CC-BY-4.0. Il convient pour calculer un alpha de Krippendorff sur des données incomplètes (nombre de juges variable) et dispose de jugements GPT-4 de référence (split `gpt4_pair`) pour valider un juge.
- **Exercice de notation multicritère : HANNA (MIT).** Il compte 3 notes par item sur 6 critères, avec des notes de LLM déjà fournies. Les sorties sont anciennes, mais le jeu est idéal pour faire calculer l'alpha par critère.
- **compar:IA.** À utiliser seulement comme corpus de prompts et de préférences françaises à un seul vote, par exemple pour un exercice sur le bruit des votes d'arène. Il ne convient pas au calcul de kappa ou d'alpha.
- Récupérer une ligne française de HelpSteer3 plus tard, quand l'index HF sera reconstruit : `/filter ... where="language"='french'`. Vérifier aussi l'échelle exacte de `individual_preference.score`.

## Cherché sans trouver

- Exemple de ligne française de HelpSteer3 : l'API `/filter` était indisponible ce jour-là (index en rechargement ou erreur d'authentification interne HF).
- Confirmation écrite qu'une paire compar:IA ne reçoit jamais plusieurs votes : ni l'article ni la fiche ne le disent. Les données sont réservées aux comptes ayant accepté les conditions, donc non interrogées.
- Licence des données TopicalChat-USR : aucune mention trouvée.
- Mode d'étiquetage détaillé de RewardBench : l'article complet n'a pas été lu.
- Jeu français public avec plusieurs notes humaines individuelles par sortie de LLM : aucun trouvé en une recherche ciblée. Pas de résultat pour OpenLLM-France, l'INRIA ou le LORIA.
