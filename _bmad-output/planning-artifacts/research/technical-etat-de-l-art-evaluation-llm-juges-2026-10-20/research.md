---
title: 'Recherche technique : état de l''art de l''évaluation d''IA générative pour EvalDojo'
type: 'technical'
topic: 'Jeux multi-annotateurs, validation des juges LLM, outils d''évaluation, pédagogie, juges Azure Foundry, certifications, dérive'
decision: 'Construire le module 1 « Mesurer la mesure » (jeu de données, métriques de validation du juge), cadrer les modules suivants, choisir un juge Azure Foundry'
source: 'run'
status: complete
preset: 'standard (+ tours Opus autorisés par Anaël)'
validation: 'normal'
claims_verified: 10
claims_unverified: 3
claims_disputed: 2
created: '2026-10-20'
updated: '2026-12-20'
---

# Recherche technique : état de l'art de l'évaluation d'IA générative pour EvalDojo

**Décision servie :** construire le module 1 « Mesurer la mesure » (choix du jeu de données annoté par plusieurs humains et des métriques de validation d'un juge), cadrer les modules suivants (RAG, fine-tuning, pédagogie, dérive), choisir un juge Azure Foundry pour novembre, et repérer les certifications utiles.

**Méthode :** 7 dimensions, 15 assistants de recherche (Sonnet, puis Opus pour les compléments), 2 à 3 tours par dimension, toutes sources consultées le 2026-10-20. Confiance par affirmation : haute (vérifiée, source primaire récente), moyenne (une source crédible), basse (secondaire, ancienne ou contestée). Digests bruts dans `digests/`, journal dans `.memlog.md`.

> **Mise à jour du 2026-12-20.** Les affirmations périmées ont été revérifiées et les nouveautés d'août à décembre 2026 balayées : voir « Mise à jour du 2026-12-20 » avant les sources. Point principal : `gpt-4.1-mini`, recommandé comme juge Foundry (R4), est déprécié et sera retiré le 2027-04-14. Le reste de la synthèse tient.
>
> **Décision du 2026-12-20, prise après la recherche.** La contrainte qui imposait un juge Azure Foundry (hébergement prévu sur une plateforme d'entreprise) est abandonnée : EvalDojo doit fonctionner avec plusieurs fournisseurs et hébergeurs, d'abord en local. Les constats sur Foundry restent valables, mais R4 ne désigne plus le fournisseur du juge : Foundry devient un candidat parmi d'autres. Le choix du juge est repris dans la forge de reprise (`_bmad-output/forge/eval-dojo-reprise-recherche/`).

## Synthèse

**À faire, en bref.** Le module 1 peut démarrer tout de suite sur des données publiques et libres :

- **HelpSteer3 filtré sur le français** : 818 items en CC-BY-4.0, 1 à 3 notes individuelles par item [7][90] ;
- **MT-Bench human judgments** en complément : 960 paires notées par au moins 2 juges, en anglais, avec des données brutes non filtrées [11][90].

Aucune source ne fournit de « seuil d'accord standard » pour un juge [20][21]. La décision sur les seuils du banc `slm-quality-bench` revient donc bien à Anaël. La recherche lui donne un protocole et des repères, pas un chiffre. Pour le juge Foundry de novembre, ce sont les modèles OpenAI en **Data Zone EU** qui garantissent, d'après la documentation officielle, un traitement en UE [82]. Mistral-Large-3 le serait aussi, mais selon un tracker tiers [84]. Claude n'offre pas cette garantie [81].

**Les trois constats qui portent cette réponse**

1. **Le défaut des données est la matière du cours.** HelpSteer3 ne publie que les notes les plus concordantes. Son κ de 0,86 à 0,89 est donc gonflé par construction [7]. MT-Bench publie un accord brut qui passe de 63 % à 81 % selon le traitement des égalités [12]. Et aucun juge LLM ne passe l'alt-test sur MT-Bench ni sur SummEval [30]. Les jeux disponibles servent donc à enseigner exactement le point aveugle diagnostiqué : on ne valide jamais l'instrument de mesure.
2. **Valider un juge consiste à suivre un protocole, pas à atteindre un seuil.** Les sources convergent sur les éléments suivants [23][25][26][27][30] :
   - accord brut **et** π ou κ, TPR et TNR, matrice de confusion ;
   - protocole d'accord déclaré à l'avance ;
   - validation par dimension et par niveau (item ou système) ;
   - comparaison au plafond humain (alt-test : ω ≥ 0,5) ;
   - tests de biais (position, longueur, auto-préférence) [31][33][34].
3. **Les métriques des outils du marché sont peu validées.** La faithfulness de RAGAS s'auto-valide à 0,95, mais n'atteint que 66,9 % d'exactitude chez un tiers [40][44]. Pour les évaluateurs Foundry, envisagés pour l'hébergement, la documentation ne publie aucune validation face à des humains, et aucune évaluation indépendante n'a été trouvée [41][43]. C'est une absence constatée, pas prouvée. La compétence du module 1 s'applique donc directement aux outils de production.

**La plus grosse réserve.** Le français est mince : 818 items à l'accord surestimé. Aucun autre jeu public français à notes multiples n'a été trouvé. compar:IA n'aurait qu'un vote par item : c'est déduit de son mode de collecte, l'article ne l'écrit pas [15][90]. Pour montrer un désaccord humain réel en français, il faudra probablement **faire annoter un petit jeu par plusieurs personnes**, par exemple les collègues de l'atelier ou les sorties du pilote.

**En plus :**

- **Certifications** : aucune certification reconnue ne porte spécifiquement sur l'évaluation de LLM. Dans l'écosystème Microsoft, AI-300 (GenAIOps, 10-15 % sur l'évaluation, en anglais) est la plus alignée [101].
- **Dérive** : c'est le prolongement naturel du module 1, car le juge est lui-même un instrument bruité et versionné. Les sources sont des préprints de 2026, de confiance moyenne, et un billet de praticien, de confiance basse [122][123][128].

## 1. Jeux publics annotés par plusieurs humains

**Le critère qui élimine le plus de candidats : les notes de chaque annotateur doivent être publiées.** Sans elles, on ne peut calculer ni kappa, ni alpha, ni plafond humain. Plusieurs jeux connus échouent sur ce point :

- **Chatbot Arena** : un vote par conversation, et des sorties sous licence CC-BY-NC [1] ;
- **oasst2** : annotations agrégées en compteurs [2] ;
- **UltraFeedback** : notes produites par GPT-4, pas par des humains [3] ;
- **Aya Evaluation Suite** : des prompts, pas des notes [4] ;
- **SummEval dans sa version MTEB** : des moyennes seulement [5].

**Candidats retenus**

| Jeu | Licence | Langue | Taille | Notes individuelles | Accord publié |
|---|---|---|---|---|---|
| **HelpSteer3-Preference** [6][7][90] | CC-BY-4.0 | 14+ langues ; sous-ensemble Multilingual de 8 063 items, dont **818 en français** (790 en train, 28 en validation), compte obtenu en interrogeant les données | 40 476 | 1 à 3 notes publiées par item, dans le champ `individual_preference` (score et justification). Environ 1,3 % des items n'ont qu'une note : à filtrer | κ de Cohen pondéré quadratique 0,890 ; Multilingual 0,857 |
| **HelpSteer2 `disagreements`** [8] | CC-BY-4.0 | anglais (non vérifié) | taille non indiquée | 3 à 5 notes par attribut | non publié sur la fiche ; κ 0,465 → 0,706 après refonte des consignes, d'après l'article (non lu, confiance basse) [9] |
| **SummEval, fichier d'origine** [10] | MIT pour le dépôt ; licence du fichier non précisée | anglais | 1 600 résumés, 4 dimensions | **8 par item** (3 experts et 5 annotateurs de crowdsourcing) | non récupéré |
| **MT-Bench human judgments** [11][12][90] | CC-BY-4.0 | anglais | 3,36k jugements, 1 814 paires (question, modèles, tour), 65 juges | une ligne par juge ; **960 paires ont au moins 2 juges, 400 en ont au moins 3** (calcul sur le parquet) | accord humain-humain brut 63-67 % avec égalités, 81-82 % sans ; GPT-4 contre humains 66 % et 85 % |
| **RAGTruth** [13][14] | MIT (dépôt) | anglais | 17 790 réponses RAG | 2 annotateurs et un relecteur ; publication des notes non vérifiée | 91,8 % par réponse, 78,8 % par passage (source secondaire) |

**Le biais caché de HelpSteer3, matière première du module 1.** HelpSteer3 fait annoter chaque item par 3 à 5 personnes, mais ne publie que les **3 notes les plus concordantes**. Il exclut en plus les items où ces 3 notes divergent de plus de 2 points [6][7]. Les deux sources primaires concordent : confiance haute. L'accord calculé sur les données publiées est donc mécaniquement **surestimé**, et le plafond humain gonflé. C'est une inférence du lead, qui découle directement de la procédure décrite. Le κ publié de 0,857 à 0,890 ne se compare donc pas à un α mesuré sur des données non filtrées.

**Contre-exemples à montrer à l'apprenant** :

- **MT-Bench** publie un accord brut, sans correction du hasard, qui passe de 63 % à 81 % selon que l'on compte les égalités ou non : le taux de hasard bascule de 33 % à 50 % [12] ;
- **HelpSteer2** est passé de κ 0,465 à 0,706 après une refonte des consignes (confiance basse) [9]. Cela montre que l'accord mesure aussi la qualité des consignes.

**Le français**

| Jeu | Atout | Limite |
|---|---|---|
| HelpSteer3 Multilingual [7] | Seul jeu trouvé qui combine notes individuelles, français et licence permissive | Environ 815 items seulement, avec la réserve de sélection ci-dessus |
| **compar:IA** (ministère de la Culture) [15] | Jeu massivement francophone : 89 % de prompts en français, plus de 250 000 votes, licence Etalab 2.0 | Restrictions d'usage sur les réponses de certains modèles. Chaque utilisateur vote sur la conversation qu'il a lui-même lancée : **un seul vote par item**, déduit du mode de collecte. Pas de κ ni d'α possible. Utile seulement pour confronter un juge à une préférence humaine unique |
| Seahorse (CC-BY-4.0) [16] | — | Pas de français, contrairement à l'hypothèse de départ |
| WMT MQM [17] | — | Seulement en-de et zh-en |

**Outillage déjà prêt.** Le dépôt JUDGE-BENCH calcule déjà l'α de Krippendorff entre humains et le κ entre humains et modèle, sur 20 tâches. Sa licence n'est pas indiquée, et chaque jeu source garde la sienne [18].

**Autres jeux examinés au troisième tour** [90] :

- **Une seule étiquette par paire** : JudgeBench (MIT, étiquette issue de la justesse objective) et RewardBench (ODC-BY, étiquette issue de raisons vérifiables). Ils ne conviennent donc pas pour mesurer un accord.
- **LLMBar** : 94 % d'accord entre 2 experts sur 80 instances, mais notes individuelles apparemment non publiées.
- **TopicalChat-USR** : 3 notes individuelles sur 6 critères pour 360 réponses, mais aucune licence trouvée pour les données.
- **HANNA** (MIT) : 1 056 histoires notées par 3 évaluateurs sur 6 critères, avec en prime les notes de 4 LLM. Utile pour un exercice d'accord, mais ses sorties datent en majorité d'avant les LLM [19].

MM-Eval et ExpertQA n'ont pas été examinés.

**Aucun autre jeu français** avec plusieurs notes humaines individuelles sur des sorties de LLM n'a été trouvé.

## 2. Validation des juges LLM et des métriques

**Aucun seuil universel n'existe pour accepter un juge.** Aucune source primaire lue ne fixe de « κ minimal ». L'heuristique « κ < 0,40 : revoir la grille ; ≥ 0,61 : confiance » circule, mais de seconde main [20]. L'échelle de Landis & Koch (1977), qui en est probablement l'origine, est critiquée comme arbitraire : elle ignore les marges et la prévalence [21]. Les conventions de Krippendorff (α ≥ 0,800 fiable, 0,667 à 0,800 provisoire) qualifient la fiabilité des **étiquettes humaines** elles-mêmes, pas celle d'un juge. Ce sont des conventions, non des seuils dérivés statistiquement, à relever si une erreur coûte cher (sources secondaires, confiance moyenne) [22].

**Ce que les sources demandent de rapporter.** Elles convergent sur quatre points.

1. **Ne jamais publier l'accord brut seul.** Chez Thakur et al., l'accord en % est élevé pour presque tous les juges. Llama-3 8B dépasse 80 % d'accord pour un π de Scott de 59 seulement. Ils recommandent l'accord brut **et** le π de Scott, et écartent le κ de Cohen pour des raisons théoriques [23]. Le **paradoxe du kappa** donne le mécanisme : avec des marges déséquilibrées, un accord élevé produit un κ faible. Feinstein & Cicchetti (1990) proposent comme remèdes ppos/pneg et PABAK (source secondaire, primaire non lu) [24].
2. **Pour un verdict binaire, rapporter TPR et TNR séparément, avec la matrice de confusion.** Un juge qui dit toujours « Pass » obtient 95 % d'accord si 5 % des cas échouent [25][26]. Pearson, Spearman, Kendall, φ et MCC sont alors une seule et même statistique : en citer plusieurs ne confirme rien [26].
3. **Déclarer le protocole d'accord avant le calcul.** Le traitement des abstentions, des sorties invalides et des égalités change le résultat. Sur un même jeu, l'exactitude vaut 0,87 si l'on exclut les abstentions et 0,53 si on les compte comme classe. Rao & Callison-Burch proposent une checklist en 11 points (préprint de juillet 2026, confiance moyenne) [26].
4. **Valider par dimension et par niveau.** Le κ expert-LLM varie de 0,17 à 0,86 selon la dimension sur un même juge [27]. Un juge faible au niveau de l'item peut classer correctement des **systèmes**, comme le peut une métrique lexicale [23]. La méta-évaluation WMT sépare d'ailleurs les niveaux système et segment, avec l'exactitude par paires et sa version « soft » (SPA), adoptée en 2024 [28][29].

**Plafond humain : deux protocoles opérationnels.**

- **Comparer le juge à l'accord inter-humains.** Chez Thakur et al., l'humain contre le vote majoritaire atteint π = 96,2. Les meilleurs juges plafonnent vers 0,88, environ 8 points sous l'humain. Leurs scores s'écartent jusqu'à 5 points de ceux des humains malgré π > 80 [23].
- **L'alt-test** (Calderon et al., 2025) répond à la question « le juge peut-il remplacer un annotateur ? ». On retire tour à tour chaque annotateur, puis on compare l'alignement du LLM avec les autres à celui de l'annotateur retiré. La comparaison passe par un test t apparié avec marge ε : 0,2 pour des experts, 0,15 pour des annotateurs qualifiés, 0,1 pour du crowdsourcing. On applique une correction Benjamini-Yekutieli. **Le juge passe si au moins la moitié des annotateurs sont battus (ω ≥ 0,5).** Il faut au moins 3 annotateurs et 50 à 100 items, avec un minimum de 30 [30]. Sur 10 jeux, 9 ont au moins un LLM qui passe, mais **aucun ne passe sur MT-Bench ni sur SummEval** (résumé d'outil, confiance moyenne) [30].

**Protocole de praticien (Husain).** Le juge est traité comme un classifieur :

- environ 100 exemples par mode d'échec, avec des intervalles trop larges sous 60 ;
- découpage few-shot / dev / test, prompt gelé, test lancé une seule fois [25] (voir aussi section 4).

**Biais mesurés et atténuations**

| Biais | Mesure | Atténuation | Source |
|---|---|---|---|
| Position | GPT-4 juge : 51,3 % de victoires en 1re position contre 23,8 % en 2e ; 46 % de verdicts inversés quand on échange l'ordre | Calibrage multi-évidences + équilibrage de position : κ avec humains 0,24 → 0,37 ; avec 20 % de relecture humaine : 0,56, niveau d'un humain moyen (0,54) | [31] |
| Position (modèles 2024) | Robustesse 0,57 (ChatGPT) à 0,83 (Claude 3.5) avec 2 réponses ; sous 0,5 avec 3-4 réponses | — | [32] |
| Longueur / verbosité | Taux de victoire du modèle de référence de 22,9 % à 64,3 % selon que la réponse est concise ou verbeuse | AlpacaEval LC : 41,9-51,6 %. Spearman avec Chatbot Arena 0,94 → 0,98, **non significatif** (p = 0,07) | [33] |
| Auto-préférence | GPT-4 reconnaît ses propres textes à 73,5 % ; auto-préférence 0,71 à 0,91 selon le jeu | Juge d'une autre famille que le générateur | [34][35] |
| Mono-juge | — | Panel de petits juges de familles différentes (PoLL) : meilleur qu'un grand juge seul, plus de 7× moins cher | [36] |

**Dérive des critères.** Les critères s'affinent en notant : la grille et le juge se valident par itérations [37].

**Ce que disent les éditeurs.** OpenAI demande de calibrer le juge sur des annotations humaines, de contrôler la longueur, et de préférer la comparaison par paires ou le pass/fail. Il ne donne **ni métrique ni seuil** [38]. La partie lue de la documentation d'Anthropic se limite à conseiller un juge différent du générateur [39]. Aucune recommandation de NIST, Google ou Microsoft sur la validation d'un juge n'a été trouvée.

## 3. Outils d'évaluation du marché : ce qu'ils mesurent vraiment

**Un même nom recouvre des calculs différents.** La « faithfulness » ou « groundedness » se calcule de trois façons :

| Outil | Calcul | Source |
|---|---|---|
| RAGAS | Décompose la réponse en énoncés, vérifie chacun contre le contexte et calcule un ratio | [40] |
| Évaluateurs Foundry | Juge LLM qui note de 1 à 5, avec un seuil de 3 | [41] |
| Groundedness Pro | Booléen rendu par Azure AI Content Safety | [41] |
| TruLens | Réunit les trois mêmes contrôles (pertinence du contexte, ancrage, pertinence de la réponse) sous le nom de « RAG triad ». Il promet une réponse « sans hallucination » si les trois sont bons, formule à nuancer. Aucune validation publiée sur sa page | [42] |

Foundry sépare utilement deux familles de métriques de récupération [41] :

- **métriques classiques** (NDCG, XDCG) calculées sur des jugements de pertinence humains ;
- **juge LLM sans étiquettes** (Retrieval).

**La validation contre les humains est rare et le plus souvent faite par l'auteur de l'outil.**

- **Auto-validation de RAGAS.** Son article rapporte un accord avec les humains de 0,95 (faithfulness), 0,78 (answer relevance) et 0,70 (context relevance). La base est WikiEval : 50 questions, 2 annotateurs [40].
- **Rien chez Microsoft.** La documentation des évaluateurs Foundry ne publie aucune corrélation avec des humains [41].
- **Aucune évaluation indépendante chiffrée** n'a été trouvée pour DeepEval, TruLens ni les évaluateurs Foundry [43].

**Les évaluations par des tiers, toutes faites par des acteurs intéressés, convergent :**

| Étude | Résultat | Réserve | Source |
|---|---|---|---|
| HaluBench (Patronus AI) | **Faithfulness RAGAS : 66,9 % d'exactitude**, contre 86,5 % pour GPT-4o en juge et 87,4 % pour Lynx-70B | Éditeur concurrent | [44] |
| RAGChecker (Amazon) | Corrélation de Pearson avec l'humain : RAGChecker 61,9, RAGAS 48,3, TruLens 35,2, ARES 17,8, pour un **plafond inter-annotateurs de 70,1** | Auteurs d'un outil concurrent | [45] |
| GroUSE (COLING 2025) | 144 tests unitaires sur 7 modes d'échec : GPT-4 en juge réussit 95 %, les humains 96 %, Prometheus 2 environ 53 %. RAGAS et DeepEval échouent sur plusieurs tests, résultats présentés dans une figure seulement | Versions des outils non indiquées dans aucune de ces études | [46] |
| RAGTruth | Un Llama-2-13B fine-tuné détecte mieux les hallucinations (F1 78,7) qu'un prompt GPT-4 (63,4, avec de nombreux faux positifs) | — | [47] |
| FaithBench | Sur les cas difficiles, les meilleurs détecteurs tombent vers 50 % | Seul le résumé a été lu | [48] |

**Combiner un juge et un petit échantillon humain.** ARES corrige son juge par *prediction-powered inference* (PPI) avec 150 à 300 annotations humaines, et fournit un intervalle de confiance à 95 % d'environ 6 à 7 points [49]. Le classement des systèmes est bon sur les systèmes réels, mais s'effondre hors domaine :

| Contexte | τ de Kendall |
|---|---|
| Systèmes réels | 0,91 à 0,97 |
| Code, multilingue, extraction (hors domaine) | 0,28 à 0,38 |

**Recherche documentaire : bon au niveau du système, fragile au niveau de l'item.**

- **Effet du prompt.** Le κ de GPT-4 juge de pertinence varie de **0,20 à 0,64** selon le gabarit de prompt (Thomas et al.) [50].
- **Item contre système.** UMBRELA (GPT-4o) obtient un κ de 0,31 à 0,37 par item, mais un τ de 0,87 à 0,94 sur le classement des systèmes [51].
- **Limites au sommet du classement (Clarke & Dietz)** [52] :
  - le τ tombe à **0,51 sur le top 20** ;
  - un système construit avec GPT-4o est **5e en évaluation automatique et 28e en évaluation humaine** ;
  - le τ devient négatif quand le même LLM sert de re-ranker et d'évaluateur.
- **Ancrage de l'annotateur (TREC RAG 2024, évaluation du support).** L'accord exact humain-GPT-4o est de 56 % quand l'humain juge de zéro, et de 72 % quand il corrige la prédiction du LLM [53].

**Fonctions d'alignement juge/humain dans les outils.**

- **Confirmées** :
  - LangSmith « Align Evals » (juillet 2025, confiance moyenne) [54] ;
  - Arize AX : 20 à 50 exemples, cible d'accord supérieure à 0,85 [55] ;
  - MLflow 3.4+ : alignement par retours humains [56].
- **Non confirmées en documentation officielle** : Phoenix open source, Promptfoo, DeepEval, Opik.

**Fine-tuning.**

- **Foundry** : un job ne rapporte que la perte et la *token accuracy*, en entraînement et en validation. La documentation demande d'évaluer la tâche à part, sur des données tenues hors de l'entraînement [57].
- **OpenAI** : sa documentation des graders signale le « grader hacking » (bon score au juge, mauvais en évaluation humaine) [58].
- **Contamination** : du contenu de benchmark absorbé à l'entraînement gonfle les scores. Sur HumanEval réécrit, la performance de 51 LLM baisse de 39,4 % en moyenne (chiffre de seconde main) [59].

Conséquence pour tester un modèle fine-tuné : jeu de test privé ou postérieur à la date de coupure, contrôle du chevauchement de n-grammes, comparaison sur des items réécrits [59].

**Vitalité et licences** (relevé GitHub du 2026-10-20). Phoenix, TruLens, DeepEval, Promptfoo, Inspect AI, Opik et MLflow ont publié en septembre ou octobre 2026. La dernière release de RAGAS date du 13 janvier, année non affichée : vitalité à surveiller [43]. Côté licences [74] :

- **Apache-2.0** : RAGAS, DeepEval, Opik, MLflow ;
- **MIT** : TruLens, Promptfoo, Inspect AI, lm-eval-harness, lighteval ;
- **Elastic License 2.0** : **Phoenix**, qui interdit de l'offrir comme service hébergé.

## 4. Pédagogie des formations existantes

**Ce que font les formations.** L'offre se répartit en quatre familles, qu'aucune source lue ne réunit :

- **un cours payant en cohorte centré sur l'analyse d'erreurs** : « AI Evals for Engineers & PMs » de Husain et Shankar, sur Maven [60] ;
- **des cours courts gratuits orientés outils** : DeepLearning.AI « Evaluating AI Agents » [61], le cours d'évaluation de W&B (confiance basse, page non ouverte) [62] ;
- **des guides de référence sans exercices** : le *LLM Evaluation Guidebook* de Hugging Face, dont le dépôt GitHub est marqué « no longer maintained » [63] ;
- **des modules d'éditeur centrés sur le portail** : Microsoft Learn, avec un seul exercice pratique sur 8 unités [64] ; la documentation d'Anthropic, organisée en critères et types de graders [65].

**Le cours de référence.** Le cours Husain et Shankar est le seul de l'échantillon qui place la lecture de traces et le regroupement des modes de défaillance au centre [60]. Son format n'est pas établi : 8 semaines et 33 sessions selon la page lue au premier tour, 4 semaines et 4 devoirs selon une autre page Maven et des agrégateurs. Son prix aussi est **contesté** : 4 200 USD contre 1 995 USD selon les sources [60][66]. Il délivre un certificat de complétion. Aucun examen noté n'a été trouvé.

**La méthode, documentée par son auteur, est la partie la plus réutilisable** :

1. **Open coding** : l'expert lit au moins 30 traces et note en texte libre la première erreur de chacune.
2. **Axial coding** : il regroupe ces notes en une taxonomie de modes d'échec, puis compte par catégorie. On itère jusqu'à saturation, vers une centaine de traces [67].
3. **Validation du juge**, en trois volets [67][68] :
   - **mesure** : TPR et TNR rapportés séparément, car l'accord brut trompe quand les classes sont déséquilibrées ;
   - **découpage** : train 10-20 %, dev 40-45 %, test caché 40-45 % évalué une seule fois ;
   - **taille** : 30 à 50 cas Pass et autant de Fail, soit une centaine d'exemples par mode d'échec. Sous 60 exemples, les intervalles de confiance sont trop larges.
4. **« Critique shadowing »** : un expert du domaine rend un verdict binaire accompagné d'une critique écrite, qui sert d'exemple au juge [68].

L'auteur rapporte un accord supérieur à 90 % en trois itérations. C'est un cas unique, donc confiance moyenne sur sa portée.

**Dérive des critères.** Shankar et al. montrent qu'on définit ses critères *en notant* des sorties : les critères dépendent de ce qu'on a vu, et l'alignement entre juge et humain reste itératif [69]. Seul le résumé a été lu.

**Les lacunes observées** :

- calcul d'accord juge/humain fait par l'apprenant ;
- annotation corrigée automatiquement ;
- évaluation de l'apprenant autre qu'un quiz ou un certificat de complétion.

Ces trois éléments n'apparaissent dans aucune des pages lues [60][61][64]. Aucune formation francophone dédiée à l'évaluation de LLM n'a été trouvée, seulement des formations RAG/LLM généralistes (confiance basse) [70]. Aucun avis indépendant d'apprenant n'a été trouvé : seulement des pages commerciales ou affiliées.

**Principes pédagogiques transposables (confiance moyenne : références primaires identifiées, textes intégraux non lus).**

| Principe | Résultat | Source |
|---|---|---|
| Effet de test | Se tester bat la relecture à long terme, alors que la relecture gonfle la confiance de l'apprenant | [71] |
| Inversion de l'expertise | Les exemples résolus aident les novices, mais gênent les apprenants avancés : il faut estomper le guidage | [72] |
| Calibration de la confiance | Elle s'entraîne par séries de questions avec retour individualisé | [73] |

Ces effets ont été mesurés sur d'autres tâches que le jugement d'évaluations : leur transfert reste une hypothèse.

## 5. Modèles Azure Foundry utilisables comme juges

**Catalogue.** Microsoft vend en direct les modèles OpenAI : GPT-4.1 et ses variantes mini et nano, GPT-5 à 5.6, et GPT-6 dans ses versions astra, sol et luna, arrivées en septembre 2026. Les variantes `*-chat` de GPT-5.x ont été retirées entre mai et juin 2026 [80].

D'autres familles sont aussi vendues en direct par Microsoft [80] :

- Mistral : Mistral-Large-3 et mistral-medium-3-5, en Preview ;
- Meta : Llama 4 Maverick et Llama 3.3 70B. Ni l'un ni l'autre ne prend en charge les appels d'outils ni le JSON, ce qui gêne pour un juge ;
- DeepSeek V4, Grok 4.7, Cohere Command A, Kimi.

Claude (Sonnet, Opus et Haiku 5.5, Fable 5.1…) relève d'une autre offre : il est facturé via Azure Marketplace, dans la catégorie « partners and community » [81]. Aucun modèle juge open dédié (Prometheus ou équivalent) n'apparaît dans les pages lues. Confiance basse : le catalogue complet du portail n'a pas été parcouru [80].

**Résidence des données en UE : critère discriminant.** La Data Zone Standard EU garantit un traitement dans un État membre de l'UE. Elle couvre les modèles suivants [82] :

| Modèle | Régions en Data Zone EU |
|---|---|
| gpt-4.1, gpt-4.1-mini, gpt-5-mini | France Central, Sweden Central, West Europe et 4 autres |
| gpt-5.4-mini, gpt-5.6-sol, gpt-6-sol | Toutes les régions UE du tableau sauf North Europe |
| gpt-5.5 | Les 10 régions UE du tableau |

Claude n'est déployable en Europe qu'à **Sweden Central, en Global Standard**. Ce mode peut traiter les données dans n'importe quelle région Azure, et la Data Zone de Claude n'existe qu'aux États-Unis [81]. InfoQ confirme ce point, et ajoute qu'Anthropic reste sous-traitant des données [83]. Le statut est donc **vérifié** par deux éditeurs. Mistral-Large-3 serait disponible en Data Zone dans 13 régions UE, selon un tracker tiers (confiance moyenne) [84].

**Capacités utiles à un juge** :

| Capacité | Constat | Source |
|---|---|---|
| Sorties structurées (schéma JSON) | Disponibles pour tous les GPT-5.x, GPT-6 et GPT-4.1 | [80][85] |
| `temperature` et `logprobs` | **Absents** sur les modèles de raisonnement, donc sur toute la série GPT-5.x. GPT-6 Astra est la seule exception | [85] |
| Variance du juge | Ne se règle pas par la température : elle se maîtrise par un schéma de sortie et par `reasoning_effort`, et se mesure par répétition | [85] |
| Logprobs de GPT-4.1-mini | Non-raisonnement, donc hors de la liste d'exclusion. Support plausible, **non vérifié** | — |
| Claude 5.x dans Foundry | Pas de `temperature` ; `top_p` fixé à 0,99 ; `output_format` seulement avec la réflexion adaptative | [81] |

Le calcul de score pondéré par les logprobs nécessite donc un modèle non-raisonnement ou GPT-6.

**Évaluateurs intégrés.** Groundedness, Relevance, Retrieval, Coherence, Fluency, Intent Resolution et Task Adherence sont des juges LLM. Ils prennent un `deployment_name` libre parmi les modèles GPT, rendent une note de 1 à 5 avec un seuil par défaut de 3, et justifient leur note. Rubric et les graders Azure OpenAI sont en preview. Groundedness Pro passe par Azure AI Content Safety et rend un booléen [86][87]. La documentation ne publie aucune validation de ces évaluateurs face à des humains (voir section 3).

**Prix indicatifs** en USD par million de tokens, entrée / sortie, en Data Zone UE. Source : tracker tiers, car la page officielle n'affiche pas les montants en lecture automatique. Confiance moyenne, **à reconfirmer dans le calculateur Azure** [88][89].

| Modèle | Prix Data Zone UE |
|---|---|
| gpt-5-mini | 0,275 / 2,20 |
| gpt-4.1-mini | 0,44 / 1,76 |
| Mistral-Large-3 | 0,55 / 1,65 |
| gpt-5.4-mini | 0,825 / 4,95 |
| gpt-5.5 | 5,50 / 33 |

Le surcoût de la Data Zone est d'environ 10 % sur le tarif Global pour les quatre modèles relevés.

Restent à vérifier :

- prix officiels ;
- dates de retrait de gpt-4.1 et de gpt-5 ;
- quotas TPM/RPM ;
- logprobs de gpt-4.1-mini.

## 6. Certifications professionnelles

**Aucune certification reconnue et surveillée ne porte spécifiquement sur l'évaluation de LLM.** L'évaluation est un domaine parmi d'autres dans des certifications d'ingénierie GenAI, à un poids de 7 à 15 %. Le seul examen surveillé dédié qu'on ait trouvé est commercial et porte sur l'annotation plutôt que sur la conception d'évaluations : « AI Evaluator Certification » d'Annotation Academy, 249 USD, source secondaire [100]. Les cours comme celui de Husain et Shankar délivrent un certificat de complétion, pas un examen [60].

| Certification | Poids de l'évaluation | Ce qui est évalué sur l'évaluation GenAI | Format, prix | Français | Source |
|---|---|---|---|---|---|
| **Microsoft AI-300** (MLOps / GenAIOps Engineer Associate) | **« GenAI QA and observability » 10-15 %**, plus RAG et fine-tuning 10-15 % | Jeux de test, groundedness, relevance, coherence, fluency, évaluations de risque, workflows d'évaluation automatisés, A/B en RAG, suivi du fine-tuning | Surveillé, 120 min, renouvellement annuel gratuit ; prix selon le pays | **Non** (anglais) | [101][102] |
| **Microsoft AI-103** (Azure AI Apps and Agents Developer Associate) | Pas de domaine dédié | Items épars : évaluateurs Foundry, évaluations de sécurité, évaluation d'agents, monitoring du grounding | Surveillé, 120 min, renouvellement annuel gratuit | **Oui** | [103][104] |
| **AWS AIP-C01** (Generative AI Developer – Professional) | Domaine 5 : 11 % | Le blueprint le plus explicite : LLM-as-a-Judge, évaluation RAG, qualité de récupération, Bedrock Model/Agent Evaluations, portes de qualité, annotation humaine, taux d'hallucination | 75 questions, 180 min, 300 USD | Non (EN, JA, KO, ZH) | [105][106] |
| **Databricks** Generative AI Engineer Associate | Section 6 « Evaluation and Monitoring » : 12 % selon la page de certification, **poids absent** du guide de mars 2026 (**contesté**) | `mlflow.genai.evaluate()`, juges avec ou sans vérité de référence, scorers personnalisés, retours d'experts métier | 45 questions, 90 min, 200 USD, valable 2 ans | Non vérifié (EN, JA, PT-BR, KO selon le premier tour) | [107][108] |
| **Google** Professional ML Engineer (guide du 2026-06-01) | Items en 2.3 et 6.2 | « model evaluation metrics and LLM-as-a-judge », évaluation continue | 2 h, 200 USD | Non (EN, JA) | [109] |
| **NVIDIA NCP-GENL** | Évaluation 7 % (+ monitoring 7 %) | Métriques, cadre d'évaluation, benchmarking, analyse d'erreurs | 120 min, 200 USD, 2 ans ; statut « Coming soon » ambigu | Non | [110] |
| **ISTQB CT-AI v2.0** (avril 2026) | Chapitre sur le test de GenAI/LLM, poids non vérifié | Red teaming, oracles, approches statistiques ; LLM juge non confirmé | QCM ; prérequis CTFL ; prix de l'examen en France non trouvé | **Oui** (syllabus français du CFTL) | [111][112] |
| **IAPP AIGP** | Non vérifié | Gouvernance, pas de technique d'évaluation | 649 / 799 USD | Non vérifié | [113] |

Le guide d'étude de Google Generative AI Leader n'a pas été lu. La date de retrait d'AI-102 et les prix en France ne sont pas vérifiés sur une page officielle.

## 7. Mesures appliquées à la dérive (drift)

**Typologie.** Six dérives se distinguent. Les méthodes de détection pour le corpus RAG et le prompt ne sont pas sourcées.

| Dérive | Ce qui change | Détection | Source |
|---|---|---|---|
| Entrées | Distribution des requêtes | Tests sur embeddings ou descripteurs de texte | [125][126][127] |
| Corpus RAG | Documents indexés | Mêmes tests et rejeu d'un jeu de requêtes. *Non sourcé* | — |
| Modèle évalué | Comportement d'une API à identifiant constant. GPT-4 passe de 84 % à 51 % sur les nombres premiers entre mars et juin 2023 | Rejeu périodique d'un jeu fixe, détection de rupture | [120] |
| Prompt | Gabarit modifié | Versionnage et rejeu. *Non sourcé* | — |
| **Juge** | Version, sévérité, bruit d'un appel à l'autre | Test-retest, ancrage humain dans le temps, épinglage de version | [121][122][123][124] |
| Critères humains | Les critères se redéfinissent au contact des sorties | Ré-annotation périodique | [37] |

**Le juge est lui-même un instrument bruité. C'est le lien direct avec le module 1.** Quatre résultats le montrent :

- **Pas de stabilité garantie, même à température 0.** Un même juge donne des scores différents à la même entrée ; la complétude est le critère le plus instable. Le papier ne donne pas de chiffres dans le texte [121].
- **Des verdicts qui s'inversent sans rien changer.** Sur 50 essais identiques, un juge par paires inverse sa préférence dans **13,6 %** des cas en moyenne, et dans plus de 20 % des cas pour 28 % des questions. Il faut environ **11 votes** pour retrouver le verdict majoritaire avec 95 % de probabilité. En notation directe, le bruit est de 0,19 à 0,36 point sur 10. L'étude porte sur deux juges, avec un seul auteur : confiance moyenne [122].
- **Stable ne veut pas dire juste.** Une fiabilité test-retest supérieure à 0,95 coexiste avec un biais de position supérieur à 0,10. Le classement d'un juge varie jusqu'à 14 places d'un benchmark à l'autre (21 juges, résumé lu) [123].
- **Une correction rend l'accord plus stable dans le temps.** Dans une étude longitudinale sur 10 semaines, l'accord juge-humains passe d'un τ de 0,38-0,52, volatil, à 0,59-0,68 une fois le biais de position corrigé chaque semaine. Auteur unique, défauts internes signalés [124].

**Écart minimal détectable : aucune règle publiée trouvée.** La règle opérationnelle se **déduit** des sources ci-dessus, sans être énoncée par l'une d'elles : mesurer d'abord le bruit en relançant N fois le même jeu, puis n'interpréter que les écarts qui le dépassent, avec intervalles de confiance.

**Changement de version du juge.** Il peut déplacer tous les scores sans que le système évalué change : c'est la « régression fantôme ». Les seules sources sont des billets de praticiens [128]. Ils recommandent :

- d'épingler un snapshot ;
- d'enregistrer avec chaque score le modèle, le hash du prompt et la version de la grille ;
- de faire tourner l'ancien et le nouveau juge en parallèle avant de basculer ;
- de ne jamais tracer de tendance qui traverse un changement de juge.

Langfuse prend automatiquement la dernière version d'un évaluateur modifié dans ses règles en ligne [129]. Une série peut donc changer de juge à l'insu de l'équipe.

**Outils : ce qu'ils surveillent réellement.**

| Outil | Méthode | Seuils documentés | Source |
|---|---|---|---|
| Evidently | Tabulaire : KS / χ² jusqu'à 1 000 observations, Wasserstein / Jensen-Shannon au-delà. Texte : classifieur de domaine. Pour les LLM : descripteurs de texte, puis mêmes tests | p ≤ 0,05 ; distance ≥ 0,1 ; ROC AUC > 0,55 | [125] |
| Arize | Distance euclidienne entre centroïdes d'embeddings ; UMAP seulement pour visualiser | Pas de seuil par défaut | [126] |
| Foundry | Évaluation continue sur un **échantillon** du trafic (100 exécutions par heure par défaut) ; évaluation programmée sur un jeu de référence ; alertes en préversion | Pas de seuil par défaut documenté pour les alertes | [127] |

Côté pratique, les sources de praticiens (confiance basse) décrivent trois usages, sans article académique trouvé [130] :

- un juge appliqué à 1 à 5 % du trafic ;
- un échantillon dimensionné pour 95 % de confiance à ± 2 % (State Farm) ;
- des cartes de contrôle appliquées aux scores.

**Cadre réglementaire.** L'article 72 de l'AI Act impose un plan de surveillance après commercialisation **aux seuls systèmes à haut risque** [131]. Dans le texte consolidé au 27 juillet 2026, l'acte d'exécution prévu pour le 2 février 2026 est remplacé par des **lignes directrices avec modèle, au plus tard le 2 septembre 2027**, via le *Digital Omnibus on AI*. La page de la Commission le confirme : confiance haute. Le numéro du règlement modificatif (2026/1744) n'est confirmé que par des sources secondaires. La fonction MANAGE 4.1 du NIST AI RMF recommande des plans de surveillance post-déploiement, dans un cadre volontaire [132].

## Enseignements croisés

1. **L'opposition item / système traverse trois dimensions.** Un juge médiocre au niveau de l'item peut bien classer des systèmes :
   - en validation de juges : Thakur, où une métrique lexicale suffit pour classer [23] ;
   - en recherche documentaire : UMBRELA, κ 0,31-0,37 mais τ 0,87-0,94 [51] ;
   - en RAG : ARES, τ 0,91-0,97 [49].

   Ce bon classement se dégrade **en tête de classement et hors domaine** (τ 0,51 sur le top 20 [52] ; 0,28-0,38 hors domaine [49]). C'est un concept fédérateur pour l'application : toujours dire à quel niveau on valide.
2. **Valider le juge n'est pas un acte unique.** Plusieurs constats se combinent :
   - le juge est bruité même à température 0 [121][122] ;
   - les modèles GPT-5.x de Foundry n'exposent ni `temperature` ni `logprobs` [85] : la variance doit être *mesurée* par répétition, pas réglée ;
   - Langfuse change silencieusement de version d'évaluateur [129] ;
   - un changement de version du juge déplace les scores [128].

   Le module 1 (valider l'instrument) débouche donc sur la dérive (le revalider dans le temps), en passant par l'architecture : juge épinglé et versionné.
3. **La validation du juge a un coût humain chiffrable.** Les sources se recoupent sur l'ordre de grandeur :

   | Approche | Nombre d'items humains | Source |
   |---|---|---|
   | Husain | environ 100 par mode d'échec | [25] |
   | Alt-test | 50 à 100 items, au moins 3 annotateurs | [30] |
   | ARES (PPI) | 150 à 300 annotations | [49] |
   | Arize | 20 à 50 exemples | [55] |

   Pour EvalDojo, cela fixe la taille d'un exercice d'annotation réaliste.
4. **Le français manque partout** : jeux de données [90], formations [70], certifications (AI-300, AWS, Databricks sans français) [101][106]. C'est un espace libre pour EvalDojo, mais aussi une contrainte de contenu : les cas français devront souvent être produits et annotés en interne.
5. **Le choix du juge Foundry découle du module 1, pas seulement du catalogue.**
   - Un juge d'une **autre famille** que le générateur limite l'auto-préférence [34][39].
   - Un panel de familles différentes réduit les biais [36].
   - En Data Zone EU, les deux familles disponibles sont OpenAI et, d'après un tracker tiers, Mistral-Large-3 [82][84]. Elles forment un panel possible et conforme.

Les preuves contraires sont intégrées dans les sections, aucune passe red team n'ayant été lancée : auto-validation contre évaluation par des tiers (section 3), stabilité contre justesse (section 7).

## Recommandations

| # | Recommandation | Confiance | Alimente |
|---|---|---|---|
| R1 | **Données du module 1** : HelpSteer3-Preference filtré sur le français (818 items, en écartant ceux à une seule note) comme fil rouge ; MT-Bench human (960 paires, au moins 2 juges) pour un calcul sur données brutes ; SummEval d'origine (8 notes par résumé) pour un α à 8 annotateurs. Afficher la réserve de sélection de HelpSteer3 comme leçon | Haute (licences, comptes) ; l'échelle exacte des notes individuelles de HelpSteer3 reste à vérifier | Spec / PRD du module 1 |
| R2 | **Prévoir un petit jeu français annoté par plusieurs personnes**, 50 à 100 items par au moins 3 annotateurs (ordre de grandeur de l'alt-test), tiré des sorties du pilote. C'est le seul moyen d'avoir un désaccord réel en français | Moyenne (déduite du manque) | Brief / PRD |
| R3 | **Protocole de validation à enseigner et appliquer au banc** : déclarer le protocole d'accord, rapporter accord brut, π ou κ, TPR/TNR et matrice de confusion, valider par dimension, alt-test (ω ≥ 0,5, ε selon le profil des annotateurs), α de Krippendorff sur les étiquettes humaines avant usage. Par convention, au moins 0,800 pour des étiquettes fiables, et 0,667 à 0,800 pour des conclusions provisoires seulement [22] ; tests de position, de longueur et d'auto-préférence, mesure du bruit test-retest. **Les seuils chiffrés du banc restent une décision d'Anaël**, à justifier avec ces repères | Haute (protocole) ; aucun seuil sourcé | Note de décision du module 1 ; `slm-quality-bench` |
| R4 | **Juge Foundry** : deux candidats en Data Zone EU. **gpt-4.1-mini** : non-raisonnement, donc hors de la liste d'exclusion. `temperature` et logprobs y sont probables mais **à vérifier** ; 0,44 / 1,76 $ par million de tokens. **gpt-5.4-mini ou gpt-5.5** : plus forts, sans `temperature` ni logprobs. Le cas `reasoning_effort=none` n'est pas vérifié. Mistral-Large-3 en second juge d'une autre famille. Écarter Claude tant que la politique de l'organisation hébergeuse sur le Global Standard n'est pas connue. Prix à reconfirmer dans le calculateur | Moyenne (prix de source tierce ; logprobs non vérifiés) | Architecture (fournisseur interchangeable) |
| R5 | **Pédagogie** : reprendre la méthode Husain/Shankar (open/axial coding, critique écrite, TPR/TNR, découpage dev/test) et combler les manques observés : calcul d'accord par l'apprenant, annotation corrigée automatiquement, évaluation autre qu'un QCM. Les principes cités (effet de test, inversion de l'expertise, calibration) soutiennent les choix déjà faits : réponse libre d'abord, confiance 1-3 | Moyenne (sources pédagogiques non lues en entier ; transfert au jugement non démontré) | UX / PRD |
| R6 | **Module RAG** : exercice « valider un évaluateur du marché » (Groundedness de Foundry ou faithfulness de RAGAS) sur RAGTruth ou HaluBench, puis ARES/PPI pour l'intervalle de confiance avec un petit échantillon humain | Haute (sources primaires) | Epics, module RAG |
| R7 | **Dérive** : l'intégrer comme prolongement du module sur les juges (bruit test-retest, versionnage, rejeu d'un jeu de référence, échantillonnage en ligne). La passer au crible de `bmad-forge-idea`, comme Anaël l'envisage | Moyenne | Nouvelle forge d'idée |
| R8 | **Certification** : viser AI-300 (en anglais, aligné sur Foundry et GenAIOps) ; prendre les objectifs d'AWS AIP-C01 (tâche 5.1) et de Databricks (section 6) comme grille de compétences pour vérifier la couverture de EvalDojo. Aucune certification ne valide en profondeur la validation de métriques ni les jeux d'évaluation : les preuves du portfolio restent nécessaires | Haute (guides officiels) | Brief (objectif personnel) |

## Questions ouvertes

| Question | Comment y répondre |
|---|---|
| Échelle des notes individuelles de HelpSteer3 (-3 à +3 ?), exemple d'item français | Charger le parquet localement et inspecter (5 min) |
| gpt-4.1-mini expose-t-il les logprobs dans Foundry ? | Appel de test sur un déploiement |
| Prix officiels Foundry en Data Zone EU | Calculateur Azure ou portail |
| Politique de l'organisation hébergeuse sur Claude en Global Standard (Sweden Central) | Question au juridique ou à la DSI de cette organisation |
| Licences du fichier d'annotations SummEval, de JUDGE-BENCH et de TopicalChat-USR | Contacter les auteurs ou lire les fichiers LICENSE |
| Validation indépendante des évaluateurs Foundry | Aucune trouvée : EvalDojo pourrait la produire (exercice R6) |
| Phoenix, Promptfoo, DeepEval : fonction d'alignement juge/humain ? | Lire la documentation actuelle |
| Prix et date de retrait d'AI-102 ; prix d'AI-300 en France ; détail de l'IAPP AIGP ; poids réel de la section Databricks | Pages officielles par pays ou support |
| Textes intégraux des sources pédagogiques et de Krippendorff, Landis & Koch, Feinstein & Cicchetti | Lecture en bibliothèque ou par DOI avant de citer dans le contenu du cours |

## Mise à jour du 2026-12-20

**Pourquoi cette mise à jour.** Deux mois après la recherche, 10 affirmations avaient dépassé leur durée de validité. Elles ont été revérifiées en trois groupes : Foundry, réglementation et certifications, études et outils. Un balayage indépendant a aussi cherché ce qui est apparu entre août et décembre 2026, qu'une simple revérification ne montre pas. Quatre assistants de recherche ont travaillé dessus (Sonnet pour les trois groupes, Opus pour le balayage), toutes les sources ont été consultées le 2026-12-20. Leurs digests portent le préfixe `digests/refresh-2026-12-20-`. Les affirmations hors de ce périmètre gardent leur statut.

### Ce qui change pour EvalDojo

1. **Avertissement : la recommandation R4 sur le juge Foundry ne tient plus en l'état.** `gpt-4.1-mini` est passé au statut « Deprecated ». Son retrait est fixé au 2027-04-14, avec `gpt-6-luna` comme remplaçant en Global et Data Zone, et `gpt-5-mini` en déploiement régional [143]. D'après la politique de cycle de vie, un modèle déprécié reste utilisable par les clients existants seulement. Un nouvel abonnement ne pourrait donc plus le déployer [147] ; cette dernière conséquence est une déduction, pas une phrase explicite de la documentation. Les autres candidats restent en Data Zone EU, avec un retrait entre juillet et octobre 2027 [142][143]. La famille GPT-6 est arrivée en Data Zone EU [142]. Son tableau de support affiche `temperature` et `logprobs` pour les huit versions, mais le texte de la même page dit « sauf GPT-6 Astra » [144]. La contradiction a été constatée dans le navigateur le 2026-12-20 : seul un appel de test tranchera. Mistral-Large-3 est en Data Zone EU, mais au statut « Preview », sans date de retrait [143] : il fait un mauvais second juge de production. Aucun artefact aval n'a encore consommé R4. Les étapes à venir qui en dépendent sont la forge de reprise (point « juge Foundry ») et l'architecture (fournisseur interchangeable).
2. **Le marché des outils se concentre.** OpenAI a racheté Promptfoo [187] ; l'annonce ne dit rien de la licence, à vérifier sur le dépôt. Dynatrace a annoncé le rachat d'Arize (Phoenix), mais la clôture n'est pas confirmée [186]. OpenAI a fermé son service Evals le 2026-11-30 et son fine-tuning en libre-service le 2026-12-15 [199]. Patronus a retiré sa plateforme et ses juges Lynx, GLIDER et Percival, à une date non indiquée [200]. Le module fine-tuning ne peut donc pas s'appuyer sur ces services, et l'architecture doit garder les outils d'évaluation remplaçables.
3. **La question ouverte sur l'alignement juge/humain est tranchée.** MLflow propose `judge.align()` [184] et LangSmith propose « Align Evals » avec des exemples few-shot [189]. Phoenix documente seulement une méthode, outillée dans sa version commerciale [188]. Aucune fonction native n'a été trouvée dans Promptfoo ni DeepEval, mais ce point repose sur des résultats de recherche, pas sur leur documentation. Ces outils fournissent une matière d'exercice pour le module 1 : valider un juge que l'outil a « aligné ».
4. **Le fil rouge du module 1 sort renforcé.** Aucune des quatre études sur lesquelles il repose n'a été contredite (voir le tableau ci-dessous). Plusieurs travaux récents vont dans le même sens :
   - la rubrique est une variable : ses défauts font varier le juge, les juges se trompent ensemble, et des humains changent 8,6 % de leurs verdicts quand ils rejugent [190] ;
   - il faut auditer la « règle » humaine avant de calibrer le juge, avec une issue qui peut être un refus ou une abstention [191] ;
   - la forme de l'échelle et le sens des ancres changent les notes du juge [195][196].
5. **La dérive (R7) gagne une matière concrète.** Un travail montre comment certifier une nouvelle version d'évaluateur avec peu d'étiquettes [197]. Un autre recalibre en boucle la consigne d'un juge [198]. Ils sont à verser à la forge de reprise.
6. **Pour le fine-tuning**, le gain mesuré dépend souvent de la règle de mesure : deux versions d'une rubrique donnent des modèles LoRA qui divergent sur 74,8 % des items, dans un seul cas industriel [201]. Quand les rubriques servent de récompense, le choix du juge façonne le modèle entraîné, et la structure des erreurs du vérificateur compte plus que leur taux [202][203].
7. **L'évaluation d'agents prend de la place.** Elle n'était pas dans le concept initial, et la forge de reprise devra dire si elle y entre :
   - à modèle fixe, changer seulement le harnais d'un agent fait varier le score jusqu'à 29,9 points [193][194] ;
   - il existe des méthodes pour localiser l'agent qui introduit une erreur de citation [204], et des simulateurs d'utilisateurs calibrés sur les résultats réels [205] ;
   - côté outils : Transect et l'arrêt optimal des essais (UK AISI) [206][208], le flux « traces, puis annotation, puis jeu de référence » chez Microsoft et Google [209][210], et le format ouvert de traces ATIF v2.0 [211].
8. **Réglementation.** Le Digital Omnibus est adopté : règlement (UE) 2026/1744, publié au JO le 2026-07-24 [161]. L'échéance du 2 septembre 2027 pour les lignes directrices de l'article 72 tient. Les obligations sur les systèmes à haut risque s'appliquent au 2 décembre 2027 (annexe III) et au 2 août 2028 (annexe I) [161][162]. Aucun modèle de plan de surveillance n'est encore publié. Il existe une première norme harmonisée, EN 18286 (système de management de la qualité, surveillance comprise) [169][212]. ISO/IEC TS 42119-3, sur la vérification et la validation, ne repose que sur une source tierce [213].
9. **Certifications.** AI-300 est inchangé : domaine « GenAI QA and observability » à 10-15 %, en anglais seulement [165]. AI-102 a été retiré le 2026-06-30 au profit d'AI-103 [167]. Le désaccord sur Databricks est levé : la section évaluation pèse bien 12 % [163][164]. AWS AIP-C01 est toujours proposé [168].
10. **Aucun nouveau jeu d'évaluation en français** n'a été trouvé dans la période. R1 et R2 restent valables.

### Verdicts par affirmation

| Affirmation | Octobre 2026 | Décembre 2026 | Verdict |
|---|---|---|---|
| [81] Claude dans Foundry | Sweden Central en Global Standard seulement, pas de Data Zone EU | Inchangé ; Data Zone Standard ouverte aux Amériques seulement [140] | confirmée |
| [82] Modèles OpenAI en Data Zone EU | gpt-4.1-mini, gpt-5-mini, gpt-5.4-mini et gpt-5.5, France Central incluse | Toujours vrai. Ajout de gpt-5.6, de la famille GPT-6 et de Mistral (en Preview). gpt-4.1-mini est déprécié, retrait le 2027-04-14 [142][143] | **modifiée, porte une décision** |
| [85] Ni `temperature` ni `logprobs` sur GPT-5.x, sauf GPT-6 Astra | Seul GPT-6 Astra les accepte | Toujours rien sur GPT-5.x, rien de documenté avec `reasoning_effort=none`. Le tableau donne les deux paramètres aux huit GPT-6, le texte dit le contraire [144] | modifiée |
| [88] Prix en Data Zone EU | Tracker tiers | Valeurs identiques dans l'API officielle Azure Retail Prices [145] | confirmée, désormais de source officielle |
| [131] AI Act, art. 72(3) | Échéance au 2 septembre 2027, Digital Omnibus | Omnibus adopté (règlement 2026/1744) ; échéance inchangée [161] | confirmée |
| [107] Poids de l'évaluation chez Databricks | Contesté (12 % ou non publié) | 12 % dans le guide de mars et sur la page officielle ; un guide d'août 2026 existe [163][164] | renversée : le désaccord est levé |
| [30] Alt-test | v4, 2025-08 | Toujours v4, publié à ACL 2025, aucune critique trouvée [170][171] | confirmée |
| [23] Thakur, « Judging the Judges » | π de Scott, accord brut non discriminant | v6 du 2025-08-18, rien de contradictoire [172] | confirmée |
| [44] RAGAS à 66,9 % sur HaluBench | Seule mesure indépendante | Aucune nouvelle évaluation de RAGAS, DeepEval, TruLens ou Foundry face à des humains | confirmée, absence de preuve maintenue |
| [52] Clarke & Dietz | v2, critique de la circularité | v3 du 2026-01-19, non relue. TREC RAG 2025 rapporte un faible accord par jugement (κ ≤ 0,21), mais des classements proches [173][174] | nuancée |
| [43] Vitalité des outils | Tous actifs | Tous actifs. RAGAS a déménagé et publié sa 0.4.4 le 2026-11-14 [178]. Promptfoo et Phoenix ont été rachetés [186][187] | modifiée |

### Restes non vérifiés

- `logprobs` sur `gpt-4.1-mini`, et comportement réel des GPT-6 : il faut un appel de test sur un déploiement.
- Prix des modèles GPT-6 en Data Zone EU : non relevés.
- Contenu de la v3 de Clarke & Dietz, et poids de la section évaluation dans le guide Databricks d'août 2026 (PDF illisible).
- Statut exact de certaines fonctions annoncées par Microsoft à Ignite 2026 [209].
- Angles non balayés : journaux de version des outils commerciaux, actes complets d'EMNLP et de NeurIPS 2026.

## Sources

| [n] | Constat appuyé | Éditeur | Publication | Consulté | Confiance |
|---|---|---|---|---|---|
| [1] | Chatbot Arena : 1 vote/conversation, sorties CC-BY-NC-4.0 | [Hugging Face, lmsys/chatbot_arena_conversations](https://huggingface.co/datasets/lmsys/chatbot_arena_conversations) | 2023 | 2026-10-20 | haute |
| [2] | oasst2 : Apache-2.0, annotations en compteurs | [Hugging Face, OpenAssistant/oasst2](https://huggingface.co/datasets/OpenAssistant/oasst2) | 2023 | 2026-10-20 | moyenne |
| [3] | UltraFeedback : annotations GPT-4 | [Hugging Face, openbmb/UltraFeedback](https://huggingface.co/datasets/openbmb/UltraFeedback) | non daté | 2026-10-20 | haute |
| [4] | Aya Evaluation Suite : prompts, pas de notes | [Hugging Face, CohereLabs/aya_evaluation_suite](https://huggingface.co/datasets/CohereLabs/aya_evaluation_suite) | non daté | 2026-10-20 | haute |
| [5] | SummEval MTEB : moyennes seulement | [Hugging Face, mteb/summeval](https://huggingface.co/datasets/mteb/summeval) | non daté | 2026-10-20 | haute |
| [6] | HelpSteer3 : CC-BY-4.0, 40 476 items, 3 notes publiées sur 3-5 | [Hugging Face, nvidia/HelpSteer3](https://huggingface.co/datasets/nvidia/HelpSteer3) | 2025 | 2026-10-20 | haute |
| [7] | HelpSteer3 : sélection des 3 plus concordantes, κ 0,890 / 0,857, FR 10,1 % du Multilingual | [Wang et al., arXiv 2505.11475 v2](https://arxiv.org/html/2505.11475v2) | 2025-05-16 (v2 2025-10-24) | 2026-10-20 | haute |
| [8] | HelpSteer2 disagreements : notes par annotateur | [Hugging Face, nvidia/HelpSteer2](https://huggingface.co/datasets/nvidia/HelpSteer2) | 2024-10-01 | 2026-10-20 | haute |
| [9] | HelpSteer2 : κ 0,465 → 0,706 après correction des consignes | [Wang et al., arXiv 2406.08673](https://arxiv.org/abs/2406.08673) (extrait de recherche) | 2024 | 2026-10-20 | basse |
| [10] | SummEval : fichier aligned.jsonl, 3 experts + 5 crowd par résumé | [Yale-LILY/SummEval](https://github.com/Yale-LILY/SummEval) | 2020 | 2026-10-20 | haute |
| [11] | MT-Bench human : CC-BY-4.0, 3,36k jugements, colonne judge | [Hugging Face, lmsys/mt_bench_human_judgments](https://huggingface.co/datasets/lmsys/mt_bench_human_judgments) | 2023 | 2026-10-20 | haute |
| [12] | MT-Bench : accord humain-humain 63-67 % (S1), 81-82 % (S2) ; GPT-4 66 %/85 % | [Zheng et al., arXiv 2306.05685](https://arxiv.org/html/2306.05685) | 2023 | 2026-10-20 | haute |
| [13] | RAGTruth : MIT, 17 790 réponses | [ParticleMedia/RAGTruth](https://github.com/ParticleMedia/RAGTruth) | 2024 | 2026-10-20 | moyenne |
| [14] | RAGTruth : 2 annotateurs + relecteur, 91,8 % / 78,8 % | [Niu et al., arXiv 2401.00396](https://arxiv.org/pdf/2401.00396) (via résumé) | 2024 | 2026-10-20 | moyenne |
| [15] | compar:IA : 89 % FR, >250k votes, Etalab 2.0, restrictions | [arXiv 2602.06669](https://arxiv.org/html/2602.06669v1) | 2026-02 | 2026-10-20 | haute (licence, langue) |
| [16] | Seahorse : 6 langues sans FR, CC-BY-4.0 | [google-research-datasets/seahorse](https://github.com/google-research-datasets/seahorse) | non daté | 2026-10-20 | haute |
| [17] | WMT MQM : en-de, zh-en, Apache-2.0 | [google/wmt-mqm-human-evaluation](https://github.com/google/wmt-mqm-human-evaluation) | 2020-2023 | 2026-10-20 | moyenne |
| [18] | JUDGE-BENCH : code α/κ, 20 tâches, licence non indiquée | [dmg-illc/JUDGE-BENCH](https://github.com/dmg-illc/JUDGE-BENCH) | 2024 | 2026-10-20 | moyenne |
| [19] | HANNA : 1 056 histoires, 3 évaluateurs MTurk | [Chhun et al., COLING 2022](https://aclanthology.org/2022.coling-1.509) | 2022 | 2026-10-20 | moyenne |
| [90] | Données interrogées : HelpSteer3 FR = 818 items, 1-3 notes/item ; MT-Bench 960 paires ≥ 2 juges ; JudgeBench, RewardBench, LLMBar, USR, HANNA | [Hugging Face datasets-server API](https://datasets-server.huggingface.co) et articles (LLMBar [arXiv 2310.07641](https://arxiv.org/html/2310.07641), [USR](http://shikib.com/usr), [HANNA](https://github.com/dig-team/hanna-benchmark-asg)) | requêtes du 2026-10-20 | 2026-10-20 | haute (comptes), moyenne (licences) |
| [20] | Heuristique κ < 0,40 / ≥ 0,61, de seconde main | [MLflow, articles llm judgment criteria](https://mlflow.org/articles/tags/llm-judgment-criteria/) | 2026 (non précisé) | 2026-10-20 | basse |
| [21] | Landis & Koch 1977 : échelle critiquée comme arbitraire | [CASRAI, Cohen's kappa](https://casrai.org/guides/cohens-kappa) | non daté | 2026-10-20 | basse |
| [22] | Krippendorff : α ≥ 0,800 / 0,667 | [CASRAI, Krippendorff's alpha](https://casrai.org/guides/krippendorffs-alpha) | non daté | 2026-10-20 | moyenne |
| [23] | Judging the Judges : π humain 96,2, juges ≈ 0,88, accord brut non discriminant, niveau système | [Thakur et al., arXiv 2406.12624](https://arxiv.org/html/2406.12624) | 2024-06 (GEM2 2025) | 2026-10-20 | haute |
| [24] | Paradoxe du kappa, ppos/pneg, PABAK | [BMC Med Res Methodol (relais de Feinstein & Cicchetti 1990)](https://bmcmedresmethodol.biomedcentral.com/articles/10.1186/1471-2288-14-100) | 2014 | 2026-10-20 | moyenne |
| [25] | TPR/TNR, ~100 exemples/mode d'échec, dev/test, prompt gelé | [Hamel Husain, LLM-as-a-Judge](https://hamel.dev/blog/posts/llm-judge/) | 2024-10-29 (modifié 2026-09-01) | 2026-10-20 | moyenne |
| [26] | Protocole d'accord : abstentions 0,87 vs 0,53 ; équivalence des statistiques binaires ; checklist 11 points | [Rao & Callison-Burch, arXiv 2606.00093](https://www.alphaxiv.org/abs/2606.00093) | 2026-07-31 | 2026-10-20 | moyenne |
| [27] | κ 0,17-0,86 selon la dimension ; dimensionner l'échantillon humain | [Kim, arXiv 2605.16354](https://www.alphaxiv.org/abs/2605.16354) | 2026-05-08 | 2026-10-20 | moyenne |
| [28] | WMT24 : pairwise accuracy système et segment | [WMT 2024, ACL Anthology](https://aclanthology.org/2024.wmt-1.2/) | 2024-11 | 2026-10-20 | moyenne |
| [29] | Soft pairwise accuracy | [Thompson et al., arXiv 2409.09598](https://arxiv.org/pdf/2409.09598) | 2024-11 | 2026-10-20 | moyenne |
| [30] | Alt-test : procédure, ε, ω ≥ 0,5, ≥ 3 annotateurs, 50-100 items ; échec sur MT-Bench et SummEval | [Calderon et al., arXiv 2501.10970](https://arxiv.org/html/2501.10970) | 2025-01 (v4 2025-08) | 2026-10-20 | haute |
| [31] | Biais de position : 51,3 % vs 23,8 % ; κ 0,24 → 0,37 → 0,56 | [Wang et al., arXiv 2305.17926](https://arxiv.org/html/2305.17926) | 2023-05 | 2026-10-20 | haute |
| [32] | CALM : robustesse de position 0,57-0,83, 12 biais | [arXiv 2410.02736](https://arxiv.org/html/2410.02736v2) | 2024-10-03 | 2026-10-20 | moyenne |
| [33] | AlpacaEval LC : 0,94 → 0,98 (p = 0,07) ; 22,9-64,3 % vs 41,9-51,6 % | [Dubois et al., arXiv 2404.04475](https://arxiv.org/html/2404.04475) | 2024-04 | 2026-10-20 | haute |
| [34] | Auto-préférence : reconnaissance 73,5 %, préférence 0,71/0,91 | [Panickssery et al., arXiv 2404.13076](https://arxiv.org/html/2404.13076) | 2024-04 | 2026-10-20 | moyenne |
| [35] | CALM : erreur d'auto-préférence 1,2 % à 16,1 % | [arXiv 2410.02736](https://arxiv.org/html/2410.02736v2) | 2024-10-03 | 2026-10-20 | moyenne |
| [36] | PoLL : panel > grand juge, 7× moins cher | [Verga et al., arXiv 2404.18796](https://arxiv.org/abs/2404.18796) | 2024-04-29 | 2026-10-20 | haute |
| [37] | Dérive des critères | [Shankar et al., arXiv 2404.12272](https://arxiv.org/abs/2404.12272) | 2024-04-18 | 2026-10-20 | haute |
| [38] | OpenAI : calibrer sur l'humain, sans seuil | [OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices) | non datée | 2026-10-20 | haute |
| [39] | Anthropic : juge différent du générateur | [Anthropic, Define success criteria and build evaluations](https://platform.claude.com/docs/en/docs/test-and-evaluate/develop-tests) | non datée | 2026-10-20 | moyenne |
| [40] | RAGAS : calcul de faithfulness ; WikiEval 0,95 / 0,78 / 0,70, 50 questions, 2 annotateurs | [Es et al., arXiv 2309.15217](https://arxiv.org/html/2309.15217) | 2023 | 2026-10-20 | haute |
| [41] | Évaluateurs RAG Foundry : juge 1-5, seuil 3, NDCG/XDCG sur qrels, Groundedness Pro ; aucune validation humaine publiée | [Microsoft Learn, RAG evaluators](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/rag-evaluators) | MàJ 2026-08-26 | 2026-10-20 | haute |
| [42] | TruLens RAG triad : trois contrôles, aucune validation sur la page | [TruLens, RAG Triad](https://www.trulens.org/getting_started/core_concepts/rag_triad/) | non datée | 2026-10-20 | haute |
| [43] | Releases GitHub (vitalité) ; absence d'évaluation indépendante de DeepEval/TruLens/Foundry | [GitHub releases (relevé des dépôts)](https://github.com/explodinggradients/ragas/releases) | relevé 2026-10-20 | 2026-10-20 | moyenne |
| [44] | HaluBench : RAGAS faithfulness 66,9 %, GPT-4o 86,5 %, Lynx-70B 87,4 % | [Ravi et al. (Patronus AI), arXiv 2407.08488](https://arxiv.org/html/2407.08488) | 2024-07 | 2026-10-20 | haute |
| [45] | RAGChecker : Pearson 61,9 / 48,3 / 35,2 / 17,8 ; plafond 70,1 | [Ru et al. (Amazon), arXiv 2408.08067](https://arxiv.org/html/2408.08067) | 2024-08 | 2026-10-20 | haute |
| [46] | GroUSE : 144 tests, GPT-4 95 %, humains 96 %, Prometheus 2 ~53 % | [Muller et al., arXiv 2409.06595 (COLING 2025)](https://arxiv.org/html/2409.06595) | 2024-09 (v3 2025-01) | 2026-10-20 | haute |
| [47] | RAGTruth : Llama-2-13B fine-tuné F1 78,7 vs GPT-4 63,4 | [Niu et al., arXiv 2401.00396](https://arxiv.org/html/2401.00396) | 2024-05 | 2026-10-20 | haute |
| [48] | FaithBench : ~50 % sur cas difficiles | [Bao et al., arXiv 2410.13210](https://arxiv.org/abs/2410.13210) | 2024-10-17 | 2026-10-20 | moyenne |
| [49] | ARES : PPI, 150-300 annotations, IC ~6-7 pts, τ 0,91-0,97 / 0,28-0,38 hors domaine | [Saad-Falcon et al., arXiv 2311.09476 (NAACL 2024)](https://arxiv.org/html/2311.09476) | 2024-03 | 2026-10-20 | haute |
| [50] | Thomas et al. : κ 0,20 à 0,64 selon le prompt | [Thomas et al., arXiv 2309.10621](https://arxiv.org/html/2309.10621) | 2024-05 (v3) | 2026-10-20 | haute |
| [51] | UMBRELA : κ 0,31-0,37, τ 0,87-0,94 | [Upadhyay et al., arXiv 2406.06519](https://arxiv.org/html/2406.06519) | 2024-06 | 2026-10-20 | haute |
| [52] | Clarke & Dietz : τ 0,51 top 20 ; 5e vs 28e ; circularité | [Clarke & Dietz, arXiv 2412.17156 v2](https://arxiv.org/html/2412.17156v2) | 2025-06 (v2) | 2026-10-20 | haute |
| [53] | TREC 2024 RAG support : 56 % vs 72 % | [Thakur et al., arXiv 2504.15205 (SIGIR 2025)](https://arxiv.org/abs/2504.15205) | 2025-04 | 2026-10-20 | haute |
| [54] | LangSmith Align Evals | [LangChain blog](https://blog.langchain.com/introducing-align-evals) | 2025-07-29 | 2026-10-20 | moyenne |
| [55] | Arize AX : alignement juge/humain, 20-50 exemples, cible > 0,85 | [Arize docs (tutoriel align evals)](https://arize.com/docs/ax) | non datée | 2026-10-20 | moyenne |
| [56] | MLflow 3.4+ : alignement de juges par retours humains | [Databricks docs, MLflow 3 GenAI](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/) | non datée | 2026-10-20 | moyenne |
| [57] | Fine-tuning Foundry : train/valid loss, token accuracy ; évaluer à part | [Microsoft Learn, fine-tuning](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/fine-tuning) | 2026 | 2026-10-20 | moyenne |
| [58] | OpenAI graders : grader hacking, dépréciation annoncée | [OpenAI, Graders](https://developers.openai.com/api/docs/guides/graders) | non datée | 2026-10-20 | moyenne |
| [59] | Contamination : 4 niveaux, détection, mitigation ; −39,4 % sur HumanEval réécrit | [Xu et al., arXiv 2406.04244](https://arxiv.org/html/2406.04244) | 2024-06-06 | 2026-10-20 | haute (taxonomie) |
| [74] | Licences des outils (API GitHub /license) | [GitHub, arize-ai/phoenix LICENSE](https://github.com/Arize-ai/phoenix/blob/main/LICENSE) et dépôts | relevé 2026-10-20 | 2026-10-20 | haute |
| [60] | Cours AI Evals (Husain & Shankar) : format, prix 4 200 USD, certificat de complétion | [Maven / Parlance Labs](https://maven.com/parlance-labs/evals) | page vivante 2026 | 2026-10-20 | moyenne |
| [61] | Evaluating AI Agents : 15 leçons, quiz noté, pas de métrique d'accord | [DeepLearning.AI](https://www.deeplearning.ai/courses/evaluating-ai-agents) | MàJ 2026-07-16 | 2026-10-20 | moyenne |
| [62] | Cours W&B LLM apps: Evaluation, ~2 h, gratuit | [Weights & Biases](https://wandb.ai/site/courses/evals/) | non daté | 2026-10-20 | basse |
| [63] | Guidebook HF : chapitres, pas d'exercice, dépôt non maintenu | [Hugging Face](https://github.com/huggingface/evaluation-guidebook) | v. déc. 2025 | 2026-10-20 | haute |
| [64] | Module Microsoft Learn Foundry : 8 unités, 1 exercice | [Microsoft Learn](https://learn.microsoft.com/en-us/training/modules/model-catalog-evaluate/) | MàJ 2026-10-16 | 2026-10-20 | haute |
| [65] | Docs Anthropic : critères de succès, types de graders | [Anthropic](https://platform.claude.com/docs/en/docs/test-and-evaluate/develop-tests) | non datée | 2026-10-20 | moyenne |
| [66] | Prix et format concurrents du cours Maven (1 995 USD, 4 semaines) | [Maven](https://maven.com/courses/ai/evals) et agrégateurs | non daté | 2026-10-20 | basse |
| [67] | Open/axial coding, ~100 traces, découpage train/dev/test, TPR/TNR | [Hamel Husain, LLM evals FAQ](https://hamel.dev/blog/posts/evals-faq/) | 2026-09-18 (modifié 2026-09-21) | 2026-10-20 | haute |
| [68] | Critique shadowing, validation itérative du juge, >90 % d'accord (cas unique) | [Hamel Husain, LLM-as-a-Judge](https://hamel.dev/blog/posts/llm-judge/) | 2024-10-29 (modifié 2026-09-01) | 2026-10-20 | haute |
| [69] | Dérive des critères, EvalGen | [Shankar et al., arXiv 2404.12272](https://arxiv.org/abs/2404.12272) | 2024-04-18 | 2026-10-20 | haute (abstract) |
| [70] | Offres FR : formations RAG/LLM généralistes seulement | [The Intelligence Academy](https://www.the-intelligence-academy.com/formations/formation-rag) | 2026 | 2026-10-20 | basse |
| [71] | Effet de test (retrieval practice) | [Roediger & Karpicke, Psychological Science 17(3)](https://psychology.ecu.edu/wp-content/pv-uploads/sites/216/2019/03/Roediger-Karpicke-2006.pdf) | 2006 | 2026-10-20 | moyenne |
| [72] | Inversion de l'expertise | [Kalyuga, Educational Psychology Review](https://www.doi.org/10.1007/S10648-007-9054-3) | 2007 | 2026-10-20 | moyenne |
| [73] | Entraînement à la calibration avec retour | [Lichtenstein & Fischhoff, rapport DTIC](https://apps.dtic.mil/sti/pdfs/ADA102255.pdf) | 1980-1981 | 2026-10-20 | basse |
| [80] | Catalogue OpenAI et autres familles sold by Azure ; retrait des *-chat ; sorties structurées | [Microsoft Learn, Foundry Models sold by Azure](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure) | MàJ 2026-10-08 | 2026-10-20 | haute |
| [81] | Claude via Marketplace, Sweden Central GS seulement, DZ US ; paramètres Claude | [Microsoft Learn, Models from partners and community](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-from-partners) | MàJ 2026-09-22 | 2026-10-20 | haute |
| [82] | Régions Data Zone EU des modèles OpenAI | [Microsoft Learn, Region availability](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability) | MàJ 2026-10-19 | 2026-10-20 | haute |
| [83] | Pas de data zone UE pour Claude ; Anthropic sous-traitant | [InfoQ](https://infoq.com/news/2026/07/claude-foundry-ga-europe/) | 2026-07 | 2026-10-20 | moyenne |
| [84] | Mistral-Large-3 : DZ 13 régions UE, 0,55/1,65 | [azurespeed.com](https://www.azurespeed.com/AzureAiModelPricing/Models/mistral-ai-mistral-large-3) | non daté (meters 2025-12 à 2026-07) | 2026-10-20 | moyenne |
| [85] | Modèles de raisonnement : ni temperature ni logprobs (sauf GPT-6 Astra) | [Microsoft Learn, Reasoning models](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning) | MàJ 2026-09-29 | 2026-10-20 | haute |
| [86] | Évaluateurs intégrés : deployment_name, 1-5, seuil 3 ; Groundedness Pro | [Microsoft Learn, Built-in evaluators](https://learn.microsoft.com/en-us/azure/foundry/concepts/built-in-evaluators) | MàJ 2026-10-08 | 2026-10-20 | haute |
| [87] | Évaluateurs RAG | [Microsoft Learn, RAG evaluators](https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/rag-evaluators) | MàJ 2026-08-26 | 2026-10-20 | haute |
| [88] | Prix gpt-4.1-mini, gpt-5-mini, gpt-5.4-mini, gpt-5.5 (GS et DZ) | [azurespeed.com](https://azurespeed.com/AzureAiModelPricing/Models/openai-gpt-5-mini) | non daté | 2026-10-20 | moyenne |
| [89] | Page officielle de prix sans montants lisibles | [Microsoft, Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) | non datée | 2026-10-20 | haute (constat) |
| [100] | AI Evaluator Certification : examen surveillé, 249 USD | [Annotation Academy](https://annotation.academy/blog/what-is-ai-evaluator-certification) | non daté | 2026-10-20 | basse |
| [101] | AI-300 : domaine GenAI QA and observability 10-15 %, anglais seulement | [Microsoft Learn, study guide AI-300](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-300) | MàJ 2026-10-15 | 2026-10-20 | haute |
| [102] | AI-300 : page d'examen | [Microsoft Learn, exam AI-300](https://learn.microsoft.com/en-us/credentials/certifications/exams/ai-300/) | 2026 | 2026-10-20 | haute |
| [103] | AI-103 : compétences mesurées, items d'évaluation épars | [Microsoft Learn, study guide AI-103](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-103) | MàJ 2026-10-15 | 2026-10-20 | haute |
| [104] | AI-103 : français disponible, 120 min | [Microsoft Learn, exam AI-103](https://learn.microsoft.com/en-us/credentials/certifications/exams/ai-103/) | 2026 | 2026-10-20 | haute |
| [105] | AIP-C01 : domaine 5, 11 %, tâches d'évaluation | [AWS, exam guide domaine 5](https://docs.aws.amazon.com/aws-certification/latest/ai-professional-01/ai-professional-01-domain5.html) | 2026 | 2026-10-20 | haute |
| [106] | AIP-C01 : 300 USD, 180 min, langues | [AWS Certification](https://aws.amazon.com/certification/certified-generative-ai-developer-professional/) | 2026 | 2026-10-20 | haute |
| [107] | Databricks : section 6 sans poids (guide Mar26) | [Databricks, exam guide Mar26](https://www.databricks.com/sites/default/files/2026-03/Databricks-Certified-Generative-AI-Engineer-Associate-Exam-Guide-Mar26.pdf) | 2026-03-18 | 2026-10-20 | haute |
| [108] | Databricks : 12 %, 200 USD, 2 ans | [Databricks, page de certification](https://www.databricks.com/learn/certification/genai-engineer-associate) | 2026 | 2026-10-20 | moyenne |
| [109] | Google PMLE : LLM-as-a-judge en 2.3, évaluation GenAI en 6.2 | [Google Cloud, PMLE exam guide](https://services.google.com/fh/files/misc/professional_machine_learning_engineer_exam_guide_english_new.pdf) | 2026-06-01 | 2026-10-20 | haute |
| [110] | NCP-GENL : évaluation 7 %, anglais, « Coming soon » | [NVIDIA](https://www.nvidia.com/en-us/learn/certification/generative-ai-llm-professional/) | 2026 | 2026-10-20 | moyenne |
| [111] | CT-AI v2.0 : chapitre GenAI/LLM | [ISTQB](https://istqb.org/istqb-releases-certified-tester-ai-testing-ct-ai-syllabus-version-2-0/) | 2026-04-21 | 2026-10-20 | haute |
| [112] | CT-AI v2.0 : syllabus français | [CFTL](https://cftl.fr/wp-content/uploads/2026/06/ISTQB-_CT-AI_Syllabus_v2.0-FR.pdf) | 2026-06 | 2026-10-20 | moyenne (non lu) |
| [113] | AIGP : prix 649/799 USD | [IAPP](https://store.iapp.org/aigp-exam/) | 2026 | 2026-10-20 | moyenne |
| [120] | GPT-4 : 84 % → 51 % (mars → juin 2023) | [Chen, Zaharia, Zou, arXiv 2307.09009](https://arxiv.org/abs/2307.09009) | 2023-07-18 | 2026-10-20 | haute |
| [121] | Variabilité d'un juge à température 0, sans écart minimal | [Lau, arXiv 2603.04417](https://arxiv.org/abs/2603.04417) | 2026-02 | 2026-10-20 | moyenne |
| [122] | Coin Flip Judge : 13,6 % d'inversions, ~11 votes, 0,19-0,36/10 | [Yagubyan, arXiv 2606.13685](https://arxiv.org/abs/2606.13685) | 2026-04-23 | 2026-10-20 | moyenne |
| [123] | Fiabilité > 0,95 et biais de position > 0,10 ; ±14 places | [Norman, Rivera, Hughes, arXiv 2606.19544](https://arxiv.org/abs/2606.19544) | 2026-06-17 | 2026-10-20 | moyenne |
| [124] | Étude longitudinale 10 semaines, τ 0,38-0,52 → 0,59-0,68 | [Wiese, PLOS ONE 21(2)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12863567/) | 2026-02-02 | 2026-10-20 | moyenne |
| [125] | Evidently : méthodes et seuils de dérive (tabulaire, texte) | [Evidently Docs, Data drift](https://docs.evidentlyai.com/metrics/explainer_drift) | non datée | 2026-10-20 | haute |
| [126] | Arize : distance entre centroïdes, UMAP pour visualiser | [Arize AX Docs, Embedding drift](https://arize.com/docs/ax/machine-learning/computer-vision/how-to-cv/embedding-drift) | non datée | 2026-10-20 | moyenne |
| [127] | Foundry : évaluation continue échantillonnée, 100 exécutions/h, golden dataset, alertes preview | [Microsoft Learn, Agent Monitoring Dashboard](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard) | 2026-09-25 | 2026-10-20 | haute |
| [128] | Régression fantôme au changement de juge ; pratiques | [Tian Pan, blog](https://tianpan.co/blog/2026-04-23-llm-judge-drift-evaluator-upgrade-phantom-regression) | 2026-04-23 | 2026-10-20 | basse |
| [129] | Langfuse : règles en ligne sur la dernière version de l'évaluateur | [Langfuse Docs, LLM-as-a-Judge](https://langfuse.com/docs/evaluation/evaluation-methods/llm-as-a-judge) | non datée | 2026-10-20 | haute |
| [130] | Pratiques de production : 1-5 % du trafic, 95 % ± 2 %, cartes de contrôle | [Tian Pan, Continuous Production Eval](https://tianpan.co/blog/2026-05-04-continuous-production-eval-statistical-quality-monitoring-llm-traffic) et extrait State Farm Engineering | 2026-05 | 2026-10-20 | basse |
| [131] | AI Act art. 72 : haut risque ; lignes directrices au plus tard le 2 sept. 2027 | [Commission européenne, AI Act Service Desk](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-72) | consolidé 2026-07-27 | 2026-10-20 | haute |
| [132] | NIST AI RMF MANAGE 4.1 | [NIST AIRC, Playbook Manage](https://airc.nist.gov/AI_RMF_Knowledge_Base/Playbook/Manage) | non datée | 2026-10-20 | moyenne |
| [140] | Claude : Global Standard UE à Sweden Central seulement, Data Zone Amériques seulement | [Microsoft Learn, Models from partners and community](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-from-partners) | MàJ 2026-12-16 | 2026-12-20 | haute |
| [142] | Modèles en Data Zone EU (GPT-5.x, GPT-6, Mistral) | [Microsoft Learn, Region availability](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability) | MàJ affichée 2026-10-19 (contenu plus récent) | 2026-12-20 | haute |
| [143] | Retraits : gpt-4.1-mini 2027-04-14, gpt-5-mini 2027-07-13, gpt-5.4-mini 2027-09-21, gpt-5.5 2027-10-26 ; Mistral en Preview | [Microsoft Learn, Model retirement schedule](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule) | MàJ 2026-12-16 | 2026-12-20 | haute |
| [144] | GPT-5.x sans temperature ni logprobs ; tableau GPT-6 contradictoire avec le texte | [Microsoft Learn, Reasoning models](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning) | MàJ 2026-12-16 | 2026-12-20 | haute (page contradictoire) |
| [145] | Prix officiels Data Zone, région francecentral | [Microsoft, Azure Retail Prices API](https://prices.azure.com/api/retail/prices) | tarifs effectifs 2026-03 à 2026-05 | 2026-12-20 | haute |
| [147] | Un modèle déprécié reste réservé aux clients existants | [Microsoft Learn, Model lifecycle and support policy](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements) | MàJ 2026-12-16 | 2026-12-20 | haute (application à gpt-4.1-mini déduite) |
| [161] | Digital Omnibus adopté : règlement (UE) 2026/1744 | [EUR-Lex, règlement 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj) | JO 2026-07-24 | 2026-12-20 | haute |
| [162] | Dates d'application haut risque ; pas de modèle de plan de surveillance publié | Synthèses juridiques (Jones Walker, Gibson Dunn, Usercentrics, CSA), par recherche web | 2026 | 2026-12-20 | moyenne |
| [163] | Databricks : section 6 « Evaluation and Monitoring » à 12 % | [Databricks, exam guide Mar26](https://www.databricks.com/sites/default/files/2026-03/Databricks-Certified-Generative-AI-Engineer-Associate-Exam-Guide-Mar26.pdf) | 2026-03-18 | 2026-12-20 | moyenne (PDF illisible à la relecture ; [164] donne aussi 12 %) |
| [164] | Databricks : 12 %, 200 USD, 2 ans ; guide d'août 2026 | [Databricks, page de certification](https://www.databricks.com/learn/certification/genai-engineer-associate) | 2026 | 2026-12-20 | moyenne |
| [165] | AI-300 : GenAI QA and observability 10-15 %, anglais seulement | [Microsoft Learn, study guide AI-300](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-300) | MàJ 2026-11-30 | 2026-12-20 | haute |
| [167] | AI-102 retiré le 2026-06-30, remplacé par AI-103 | [Microsoft Learn, Retired certification exams](https://learn.microsoft.com/en-us/credentials/retired-certification-exams) | non datée | 2026-12-20 | moyenne (extrait de recherche) |
| [168] | AWS AIP-C01 toujours proposé, 300 USD | [AWS, Certified Generative AI Developer – Professional](https://aws.amazon.com/certification/certified-generative-ai-developer-professional/) | non datée | 2026-12-20 | moyenne |
| [169] | EN 18286, première norme harmonisée de l'AI Act | [EUR-Lex, décision d'exécution 2026/2274](https://eur-lex.europa.eu/eli/dec_impl/2026/2274/oj) | JO 2026-10-14 | 2026-12-20 | haute |
| [170] | Alt-test : toujours en v4 | [Calderon et al., arXiv 2501.10970](https://arxiv.org/abs/2501.10970) | v4 2025-08-08 | 2026-12-20 | haute |
| [171] | Alt-test publié à ACL 2025 | [ACL Anthology, 2025.acl-long.782](https://aclanthology.org/2025.acl-long.782) | 2025 | 2026-12-20 | moyenne (page non ouverte) |
| [172] | Judging the Judges : v6, rien de contradictoire | [Thakur et al., arXiv 2406.12624](https://arxiv.org/abs/2406.12624) | v6 2025-08-18 | 2026-12-20 | haute |
| [173] | Clarke & Dietz : v3 | [Clarke & Dietz, arXiv 2412.17156](https://arxiv.org/abs/2412.17156) | v3 2026-01-19 | 2026-12-20 | moyenne (v3 non relue) |
| [174] | TREC RAG 2025 : κ ≤ 0,21 par jugement, τ élevés entre runs | [Upadhyay et al., arXiv 2603.09891](https://arxiv.org/abs/2603.09891) | 2026-03-10 | 2026-12-20 | moyenne |
| [178] | RAGAS : nouveau dépôt, release 0.4.4 le 2026-11-14 | [GitHub, vibrantlabsai/ragas](https://github.com/vibrantlabsai/ragas) | 2026-11-14 | 2026-12-20 | haute |
| [184] | MLflow : `judge.align()` | [MLflow, Judge Alignment](https://mlflow.org/docs/latest/genai/eval-monitor/scorers/llm-judge/alignment/) | 2026 | 2026-12-20 | haute |
| [186] | Rachat d'Arize par Dynatrace annoncé, clôture non confirmée | [Moor Insights, Dynatrace–Arize](https://moorinsightsstrategy.com/field-notes/dynatrace-arize-acquisition/) | 2026-08 | 2026-12-20 | moyenne |
| [187] | Rachat de Promptfoo par OpenAI (licence non mentionnée par l'annonce) | [OpenAI, rachat de Promptfoo](https://openai.com/blog/openai-to-acquire-promptfoo) | 2026-03-09 | 2026-12-20 | haute |
| [188] | Phoenix : méthode d'alignement juge/humain documentée | [Arize, Measuring human–LLM judge alignment](https://arize.com/blog/measuring-human-llm-judge-alignment/) | 2026 | 2026-12-20 | moyenne |
| [189] | LangSmith : évaluateurs few-shot (Align Evals) | [LangChain, Few-shot evaluators](https://docs.langchain.com/langsmith/create-few-shot-evaluators) | 2026 | 2026-12-20 | moyenne |
| [190] | La rubrique comme variable ; 8,6 % de verdicts humains changés au re-jugement | [Li et al., arXiv 2612.22475](https://arxiv.org/abs/2612.22475) | 2026-12-14 | 2026-12-20 | moyenne (prépublication) |
| [191] | Auditer le benchmark humain avant de calibrer le juge | [Ghajari et al., The Ruler and the Judge, NeurIPS 2026](https://neurips.cc/virtual/2026/poster/139474) | 2026-12 | 2026-12-20 | moyenne |
| [193] | Le harnais fait varier le score d'un agent jusqu'à 29,9 points | [Hugging Face, Agentic evals](https://huggingface.co/blog/agentic-evals) | 2026-11-23 | 2026-12-20 | moyenne |
| [194] | Règles de rapport pour évaluer des agents sur le Hub | [Hugging Face, Evaluating agents entirely on the Hub](https://huggingface.co/blog/agent-evals-on-the-hub) | 2026-11-28 | 2026-12-20 | moyenne |
| [195] | La topologie de l'échelle change les notes du juge | [Kim et al., arXiv 2611.26077](https://arxiv.org/abs/2611.26077) | 2026-11-19 | 2026-12-20 | moyenne (prépublication) |
| [196] | Biais de sens de l'échelle (EACL 2027 Findings) | [Kim et al., arXiv 2611.25588](https://arxiv.org/abs/2611.25588) | 2026-11-19 | 2026-12-20 | moyenne |
| [197] | Certifier une nouvelle version d'évaluateur avec peu d'étiquettes | [Mondal et al., arXiv 2609.32267](https://arxiv.org/abs/2609.32267) | 2026-09-26 | 2026-12-20 | moyenne (prépublication) |
| [198] | PromptOps : recalibrer en boucle la consigne d'un juge | [Kleinkop et al., arXiv 2611.07123](https://arxiv.org/abs/2611.07123) | 2026-11-04 | 2026-12-20 | moyenne (prépublication) |
| [199] | OpenAI ferme Evals (2026-11-30) et le fine-tuning en libre-service (2026-12-15) | [OpenAI, Deprecations](https://developers.openai.com/api/docs/deprecations) | 2026 | 2026-12-20 | haute |
| [200] | Patronus retire sa plateforme et ses juges Lynx, GLIDER, Percival | [Patronus AI, documentation](https://docs.patronus.ai/) | non datée | 2026-12-20 | moyenne |
| [201] | Deux versions de rubrique : modèles LoRA divergents sur 74,8 % des items | [Xin & Chen, arXiv 2612.16742](https://arxiv.org/abs/2612.16742) | 2026-12-10 | 2026-12-20 | basse (un seul cas industriel) |
| [202] | Rubriques comme récompense : le juge façonne le modèle entraîné | [Liu et al., arXiv 2610.21179](https://arxiv.org/abs/2610.21179) | 2026-10-15 | 2026-12-20 | moyenne (prépublication) |
| [203] | Bruit des vérificateurs en RLVR : la structure des erreurs compte plus que leur taux | [Gupta & Joshi, arXiv 2610.17824](https://arxiv.org/abs/2610.17824) | 2026-10-13 | 2026-12-20 | moyenne (synthèse) |
| [204] | Localiser l'agent fautif dans une recherche documentaire multi-agents | [Hirsch et al., arXiv 2608.24306 (EMNLP 2026)](https://arxiv.org/abs/2608.24306) | 2026-08-25 | 2026-12-20 | moyenne |
| [205] | Simulateurs d'utilisateurs calibrés sur les résultats réels | [Kantharuban & Mueller, arXiv 2610.02460](https://arxiv.org/abs/2610.02460) | 2026-10-01 | 2026-12-20 | moyenne (prépublication) |
| [206] | Transect : relire les traces d'agents et les désaccords entre juges | [UK AISI, Transect](https://www.aisi.gov.uk/blog/transect-making-large-scale-agentic-evaluations-easier-to-understand) | 2026-10-07 | 2026-12-20 | haute |
| [208] | Arrêt optimal bayésien : 57 à 97 % d'essais économisés | [UK AISI, Optimal stopping](https://www.aisi.gov.uk/blog/optimal-stopping-spending-evaluation-compute-where-it-counts) | 2026-08-27 | 2026-12-20 | haute |
| [209] | Foundry : annotation humaine de traces, rubriques depuis un jeu de référence | [Microsoft, Ignite 2026 Book of News](https://news.microsoft.com/events/ignite/2026/book-of-news/) | 2026-11 | 2026-12-20 | basse (statut des fonctions non confirmé) |
| [210] | Google agent-eval : des traces au jeu de référence | [Google Developers Blog, Evaluating AI agents](https://developers.googleblog.com/evaluating-ai-agents-moving-past-the-vibe-check/) | 2026-10-15 | 2026-12-20 | moyenne |
| [211] | ATIF v2.0, format ouvert de trajectoires d'agents | [Google Open Source Blog, ATIF v2.0](https://opensource.googleblog.com/2026/12/one-open-format-for-ai-agent-trajectories-why-were-building-atif-v2-0-with-harbor.html) | 2026-12-18 | 2026-12-20 | moyenne (adoption annoncée par les auteurs) |
| [212] | EN 18286, première norme harmonisée de l'AI Act | [Orrick, First Harmonised Technical Standard](https://www.orrick.com/en/Insights/2026/10/First-Harmonised-Technical-Standard-Published-Under-the-EU-AI-Act) | 2026-10-27 | 2026-12-20 | moyenne |
| [213] | ISO/IEC TS 42119-3 : vérification et validation | [Genorma, ISO/IEC TS 42119-3:2026](https://genorma.com/en/standards/iso-iec-ts-42119-3-2026) | 2026-12 (source tierce) | 2026-12-20 | basse |

## Carte de péremption

Calculée par `recon_kit.py staleness` à partir de la date de chaque page (fenêtres : prix, régions, capacités et versions 1 mois ; réglementaire 3 mois ; certifications et offres 6 mois ; protocoles et bruit du juge 12 mois ; jeux de données 24 mois). Les lignes « échue » ont été lues aujourd'hui mais reposent sur des pages déjà anciennes pour leur classe : les revérifier avant toute décision qui en dépend.

| Affirmation | Classe | Date de la page | À revérifier le | État |
|---|---|---|---|---|
| [88] Prix Data Zone UE des juges GPT | prix | 2026-07 | 2026-08-01 | échue |
| [81] Claude Foundry : Sweden Central en Global seulement | région | 2026-09 | 2026-10-01 | échue |
| [85] GPT-5.x sans temperature ni logprobs | capacité | 2026-09 | 2026-10-01 | échue |
| [131] AI Act art. 72(3) : lignes directrices au 2027-09-02 | réglementaire | 2026-07 | 2026-10-01 | échue |
| [107] Databricks : poids de la section évaluation | certification | 2026-03 | 2026-09-01 | échue |
| [30] Alt-test : protocole et paramètres | protocole | 2025-08 | 2026-08-01 | échue |
| [82] Modèles OpenAI en Data Zone EU | région | 2026-10 | 2026-11-01 | à jour |
| [43] Vitalité des outils (releases) | version | 2026-10 | 2026-11-01 | à jour |
| [101] AI-300 : domaine GenAI QA 10-15 %, anglais | certification | 2026-10 | 2027-04-01 | à jour |
| [60] Cours Maven : prix et format | offre | 2026-10 | 2027-04-01 | à jour |
| [122] Bruit test-retest des juges | bruit du juge | 2026-04 | 2027-04-01 | à jour |
| [7] HelpSteer3 : 818 items FR, sélection des notes | jeu de données | 2025-10 | 2027-10-01 | à jour |

Première échéance utile : **début novembre 2026**, au branchement de Foundry. Revérifier alors catalogue, régions, prix et paramètres du juge (refresh ciblé de la section 5).

### État au 2026-12-20

Les 10 affirmations échues ont été revérifiées le 2026-12-20 (voir « Mise à jour du 2026-12-20 »). Prochaines échéances :

| Affirmation | Classe | À revérifier le |
|---|---|---|
| [142][143][144][145] Catalogue Data Zone EU, retraits, paramètres, prix | région, capacité, prix | 2027-01-20, et avant tout choix de juge |
| [143] Retrait de `gpt-4.1-mini` | capacité | échéance ferme le 2027-04-14 |
| [161][169] AI Act : lignes directrices de l'art. 72, normes harmonisées | réglementaire | 2027-03-20 |
| [165][163][164] AI-300, Databricks | certification | 2027-06-20 |
| [190] à [213] Nouveautés août-décembre 2026 | landscape (proche de l'IA) | 2027-03-20 |
