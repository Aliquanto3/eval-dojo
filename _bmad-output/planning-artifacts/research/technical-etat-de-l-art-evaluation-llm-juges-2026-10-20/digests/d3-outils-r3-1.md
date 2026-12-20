# D3 — Outils d'évaluation RAG : évaluations indépendantes chiffrées (round 3)

Recherche web du 2026-10-20. Toutes les sources ont été consultées le 2026-10-20. Classes : **P** = article primaire (évaluation par des tiers ou par les auteurs eux-mêmes), **S** = synthèse ou survey, **L** = leaderboard maintenu par les auteurs.

## Constats

### 1. Accord entre les métriques RAG automatiques et les humains

**C1. GroUSE : tests unitaires de juges en QA ancrée.** Le benchmark compte 144 tests unitaires répartis sur 7 modes d'échec : informations hors sujet, réponse à une question sans réponse possible, omission d'une information pertinente, refus à tort, refus suivi de hors-sujet, citation manquante ou fausse, déformation ou affirmation non étayée. Taux de réussite (tableau 3) : GPT-4 95,0 %, GPT-4-turbo 92,6 %, GPT-4o 85,5 %, Gemini 1.0 Pro 83,2 %, Llama-3-70B 79,2 %, Llama-3-8B fine-tuné sur les traces de GPT-4 81,4 % (83 % dans le texte), GPT-3.5-turbo 71,2 %, Prometheus 2 (7B et 8x7B) 53 à 55 %. Les annotateurs humains atteignent 96,2 %, avec un accord inter-annotateurs de 92,4 %. Les auteurs concluent qu'une forte corrélation avec GPT-4 ne garantit pas un bon juge : il faut y ajouter des tests unitaires par mode d'échec. RAGAS et DeepEval, avec GPT-4 comme juge, échouent sur plusieurs tests : c'est le cas de la faithfulness et de l'answer relevancy de RAGAS. Leurs implémentations de la faithfulness diffèrent nettement l'une de l'autre. Leurs résultats ne figurent que dans une figure (fig. 3), sans total, et les versions des outils ne sont pas indiquées.
- Source : « GroUSE: A Benchmark to Evaluate Evaluators in Grounded Question Answering », Muller, Loison, Omrani, Viaud (Illuin Technology), COLING 2025 ; arXiv 2409.06595, v1 du 2024-09-10, v3 du 2025-01-30. https://arxiv.org/html/2409.06595
- Confiance : haute pour les chiffres des juges. Moyenne pour RAGAS et DeepEval (constat qualitatif, sans version). Classe : P.

**C2. RAGChecker : corrélation avec les jugements humains.** Le jeu compte 280 instances comparées par paires, chacune annotée par 2 des 10 annotateurs. Corrélation de Pearson / Spearman avec l'humain, sur le jugement « overall » : RAGChecker 61,9 / 60,9, RAGAS (Answer Similarity) 48,3 / 57,2, ROUGE-L 43,1 / 43,2, CRUD-RAG 41,3 / 39,7, TruLens (Answer Relevance) 35,2 / 33,6, BERTScore 33,5 / 35,6, ARES (Answer Relevance) 17,8 / 16,3. Le plafond inter-annotateurs est de 70,1 / 68,9. Sur la justesse (correctness), TruLens et ARES font moins bien que BLEU (38,9 / 35,3). La version de RAGAS n'est pas indiquée. Les auteurs sont aussi juges et parties, puisqu'ils proposent RAGChecker.
- Source : « RAGChecker: A Fine-grained Framework for Diagnosing Retrieval-Augmented Generation », Ru, Qiu, Hu et al. (Amazon AWS AI), arXiv 2408.08067 v2, août 2024. https://arxiv.org/html/2408.08067
- Confiance : haute pour les chiffres. Biais possible, car c'est une comparaison faite par les auteurs de l'outil concurrent. Classe : P.

**C3. HaluBench / Lynx : la faithfulness de RAGAS face aux juges LLM.** HaluBench contient environ 15 000 exemples. Exactitude globale : Lynx-70B 87,4 %, GPT-4o 86,5 %, GPT-4-Turbo 85,0 %, Lynx-8B 82,9 %, Llama-3-70B 80,1 %, Claude-3-Sonnet 78,8 %, **RAGAS Faithfulness 66,9 %** (seuil 0,5). Sur FinanceBench, RAGAS tombe à 59,5 % ; sur DROP, à 59,6 %.
- Source : « Lynx: An Open Source Hallucination Evaluation Model », Ravi, Mielczarek, Kannappan, Kiela, Qian (Patronus AI), arXiv 2407.08488, juillet 2024. https://arxiv.org/html/2407.08488
- Confiance : haute pour les chiffres. Les auteurs sont un éditeur commercial qui promeut son modèle. Classe : P.

**C4. RAGTruth : détecteurs d'hallucination en RAG.** Le corpus compte près de 18 000 réponses RAG annotées au niveau de la réponse et du mot. F1 au niveau de la réponse (précision / rappel) : prompt GPT-4-turbo 63,4 (46,9 / 97,9), prompt GPT-3.5 52,9, SelfCheckGPT 58,8, LMvLM 49,4, **Llama-2-13B fine-tuné 78,7** (76,9 / 80,7). Le juge GPT-4 « au prompt » signale beaucoup de faux positifs, alors qu'un petit modèle fine-tuné fait mieux.
- Source : « RAGTruth: A Hallucination Corpus for Developing Trustworthy Retrieval-Augmented Language Models », Niu, Wu, Zhu et al., arXiv 2401.00396 v2, 2024-05-17. https://arxiv.org/html/2401.00396
- Confiance : haute. Classe : P.

**C5. LLM-AggreFact : vérificateurs de faithfulness.** Le benchmark agrège 11 jeux : CNN, XSum, MediaSum, MeetingBank, WiCE, REVEAL, ClaimVerify, FactCheck, ExpertQA, LFQA, RAGTruth. Score moyen au leaderboard (11 des 39 modèles affichés) : Bespoke-MiniCheck-7B 77,4, Claude-3.5 Sonnet 77,2, Granite Guardian 3.3 76,5, GPT-4o (2024-05-13) 75,9, MiniCheck-Flan-T5-L 75,0. Les scores varient beaucoup selon le jeu : ExpertQA 59 à 61 pour tous les modèles, RAGTruth 78 à 86. L'article affirme qu'un vérificateur de 770M paramètres égale GPT-4 pour un coût « 400 fois moindre ». Le leaderboard ne dit pas si la métrique est une balanced accuracy, ni quand il a été mis à jour.
- Sources : « MiniCheck: Efficient Fact-Checking of LLMs on Grounding Documents », Tang, Laban, Durrett, EMNLP 2024, arXiv 2404.10774 (https://arxiv.org/abs/2404.10774) ; leaderboard https://llm-aggrefact.github.io/
- Confiance : haute pour l'ordre de grandeur, moyenne pour la définition exacte de la métrique. Classes : P et L.

**C6. FaithBench : sur les cas difficiles, les détecteurs sont au niveau du hasard.** Le benchmark rassemble des résumés de 10 LLM (8 familles), annotés par des experts humains, et retient les cas où les détecteurs de l'état de l'art, dont GPT-4o en juge, sont en désaccord. Sur ces cas, même les meilleurs détecteurs ont une exactitude d'environ 50 %.
- Source : « FaithBench: A Diverse Hallucination Benchmark for Summarization by Modern LLMs », Bao et al. (Vectara et al.), arXiv 2410.13210, 2024-10-17. https://arxiv.org/abs/2410.13210
- Confiance : moyenne, car seul le résumé a été lu. Le jeu est construit pour être difficile (biais de sélection). Classe : P.

**C7. TREC 2024 RAG, évaluation du « support » : GPT-4o face aux juges humains.** L'étude porte sur 45 soumissions et 36 topics. Sur une échelle à 3 niveaux, l'accord exact entre l'humain et GPT-4o est de 56 % quand l'humain juge de zéro, et de 72 % quand il corrige la prédiction du LLM (biais d'ancrage possible). Dans une analyse des désaccords, un juge humain indépendant s'accorde mieux avec GPT-4o qu'avec le premier juge humain.
- Source : « Support Evaluation for the TREC 2024 RAG Track: Comparing Human versus LLM Judges », Thakur, Pradeep, Upadhyay, Campos, Craswell, Lin, SIGIR 2025 (short paper), arXiv 2504.15205, 2025-04-21. https://arxiv.org/abs/2504.15205
- Confiance : haute. Classe : P.

### 2. ARES : un juge et un petit échantillon humain (PPI)

**C8. Principe d'ARES.** ARES génère des données synthétiques, fine-tune de petits juges (DeBERTa-v3-Large, FLAN-T5-XXL) sur trois critères (context relevance, answer faithfulness, answer relevance), puis applique la *prediction-powered inference* (PPI). Un petit jeu annoté par des humains sert à estimer l'erreur du juge (fonction « rectifier ») et à la corriger, ce qui donne un intervalle de confiance à 95 % sur le score de chaque système. Les systèmes sont classés par le milieu de leur intervalle.
- **Annotations humaines** : 300 dans les expériences principales, 200 sur AIS. La performance chute en dessous d'environ 100 à 150 annotations ; les limites citent 150 à 300.
- **Résultats** : sur les systèmes réels, le tau de Kendall est de 0,91 pour la context relevance et de 0,97 pour l'answer relevance, soit 0,16 et 0,15 de plus que RAGAS. Les intervalles mesurent environ 7,4 et 6,1 points de large et contiennent la vraie moyenne dans plus de 95 % des cas. Face à l'annotation seule de 150 exemples par système, le tau gagne 0,08 avec 78 % d'annotations en moins. Sur AIS, le taux d'hallucination est estimé à 2,5 points près.
- **Limites** : en cas de fort changement de domaine, le tau tombe à 0,28-0,38 (code, multilingue, extraction). Remplacer les étiquettes humaines par celles de GPT-4 fait perdre 0,05 à 0,30 de tau. Les domaines experts demandent des annotateurs experts, la méthode exige un GPU d'environ 32 Go, et elle n'a été testée qu'en anglais. Le gain sur RAGAS en ranking accuracy est donné à 59,9 points dans le texte et à 59,3 dans le résumé : les deux chiffres ne concordent pas.
- Source : « ARES: An Automated Evaluation Framework for Retrieval-Augmented Generation Systems », Saad-Falcon, Khattab, Potts, Zaharia (Stanford), NAACL 2024, arXiv 2311.09476 v2, 2024-03-31. https://arxiv.org/html/2311.09476
- Confiance : haute. Classe : P (évaluation par les auteurs ; la comparaison avec RAGAS n'est pas indépendante).

### 3. Juger la pertinence en recherche documentaire avec un LLM

**C9. Thomas et al. : GPT-4 en juge de pertinence.** Sur TREC-Robust, le meilleur prompt (« -DNA- » : description, narrative, aspects) atteint un kappa de Cohen de 0,64 face aux labels de référence ; une paraphrase de ce prompt atteint en moyenne 0,72. Sur 32 gabarits de prompt, le kappa va de **0,20 à 0,64**. Sur 42 paraphrases du meilleur prompt, la moyenne va de 0,50 à 0,72. Pour comparaison, les crowdworkers obtiennent 0,24 à 0,52 sur le même corpus, d'après Damessie et al. cités par l'article. Le classement de 110 runs donne un tau de Kendall de 0,77 (MAP@100) à 0,86 (P@10). En revanche, le recouvrement est faible sur les requêtes les plus difficiles (RBO 0,40 à 0,48). Chez Bing, l'exactitude relative à un crowd typique est de +28 % pour GPT-4, +24 % pour les employés et +19 % pour le meilleur crowd.
- Source : « Large language models can accurately predict searcher preferences », Thomas, Spielman, Craswell, Mitra (Microsoft), arXiv 2309.10621 v3, 2024-05-16. Le brief indique SIGIR 2024 ; la page arXiv ne cite pas de venue (non vérifié). https://arxiv.org/html/2309.10621
- Confiance : haute. Classe : P.

**C10. UMBRELA : accord faible au niveau du label, fort au niveau du classement.** UMBRELA (GPT-4o) reproduit la méthode de Thomas et al. sur TREC DL 2019-2023. Le kappa de Cohen face aux qrels humains n'est que de 0,31 à 0,37 sur l'échelle à 4 niveaux, et de 0,42 à 0,50 en binaire. Le classement des systèmes (nDCG@10) concorde pourtant bien : tau de Kendall de 0,87 à 0,94, rho de Spearman de 0,97 à 0,99. Leçon pédagogique : un juge médiocre item par item peut bien classer des systèmes.
- Source : « UMBRELA: UMbrela is the (Open-Source Reproduction of the) Bing RELevance Assessor », Upadhyay, Pradeep, Thakur, Craswell, Lin, arXiv 2406.06519, 2024-06-10. https://arxiv.org/html/2406.06519
- Confiance : haute. Classe : P.

**C11. Clarke & Dietz : les limites d'UMBRELA sur TREC RAG 2024.** Le tau de Kendall global de 0,89 (75 systèmes) masque un accord bien plus faible en tête du classement : environ 0,84 sur les 60 premiers, **0,51 sur les 20 premiers** (24 % de paires inversées), 0,56 sur les 15 premiers. Le run uwc1, construit avec des jugements GPT-4o, est **5e en évaluation automatique et 28e en évaluation humaine**. Si UMBRELA sert à la fois de re-ranker et d'évaluateur, le tau sur le top 5 tombe à -0,40, et 12 systèmes dépassent 0,95 de NDCG pour UMBRELA alors qu'ils obtiennent 0,68 à 0,72 avec les jugements humains. Les auteurs relèvent aussi que seules 27 requêtes ont été jugées par des humains, sans barres d'erreur. Leurs arguments : circularité, auto-préférence des LLM, loi de Goodhart, attaques par prompt.
- Source : « LLM-based relevance assessment still can't replace human relevance assessment », Clarke (Waterloo), Dietz (UNH), arXiv 2412.17156, v1 du 2024-12-22, v2 du 2025-06-06 (lue), v3 de janvier 2026 (non lue). https://arxiv.org/html/2412.17156v2
- Confiance : haute pour les chiffres de la v2. Le texte donne aussi 0,85 pour le top 60, une petite incohérence. Classe : P (article de position appuyé par des expériences).

### 4. Contamination des benchmarks

**C12. Survey Xu et al. (2024).** Définition : du contenu de benchmark absorbé sans intention dans les données d'entraînement gonfle ou fausse les scores. Le survey distingue quatre niveaux, de gravité croissante et de détection de plus en plus difficile :
- *sémantique* : même sujet ou même source ;
- *information* : métadonnées, distribution des labels ;
- *données* : énoncés exposés sans les labels ;
- *labels* : exposition complète.

Méthodes de détection :
- par *correspondance* : chevauchement de 13-grammes pour GPT-3, de 50 caractères pour GPT-4, inférence d'appartenance, *guided prompting* (TS-Guessing, Data Contamination Quiz) ;
- par *comparaison* : perplexité ou distribution des sorties, ordre canonique contre ordre mélangé, performance avant et après la date de coupure.

Mitigation :
- benchmarks privés ;
- benchmarks rafraîchis (LiveCodeBench, LatestEval) ;
- réécriture des items (EvoEval, DyVal 2) ;
- filtrage ;
- évaluation sans benchmark (juge LLM, Chatbot Arena).

Ordres de grandeur cités : contamination de 1 à 45 % selon le modèle (plus de 15 LLM, 6 benchmarks QCM), qui n'améliore pas toujours le score. Sur HumanEval réécrit (EvoEval, 51 LLM), la performance baisse de 39,4 % en moyenne. Un entraînement « évasif » gagne jusqu'à 15 % tout en échappant aux détecteurs.
- Source : « Benchmark Data Contamination of Large Language Models: A Survey », Xu, Guan, Greene, Kechadi (UCD), arXiv 2406.04244, 2024-06-06. https://arxiv.org/html/2406.04244
- Confiance : haute pour la taxonomie. Moyenne pour les chiffres, qui sont rapportés de seconde main. Classe : S.

**C13. Survey Chen et al. (2025) : du statique au dynamique.** Ce survey constate le passage des benchmarks statiques aux benchmarks dynamiques pour limiter la contamination. Il relève l'absence de critères standard pour juger un benchmark dynamique et propose des principes de conception. Il est accompagné d'un dépôt de méthodes (github.com/SeekingDream/Static-to-Dynamic-LLMEval).
- Source : « Recent Advances in Large Langauge Model Benchmarks against Data Contamination: From Static to Dynamic Evaluation », Chen et al., arXiv 2502.17521, v2 du 2025-09-29. https://arxiv.org/abs/2502.17521
- Confiance : moyenne, car seul le résumé a été lu. Classe : S.

**Conséquence pratique (synthèse de C12 et C13)** : pour évaluer un fine-tuning, il faut un jeu de test privé ou postérieur à la date de coupure du modèle de base, contrôler le chevauchement de n-grammes avec les données d'entraînement et comparer les scores sur une version réécrite du benchmark. Un écart important signale une contamination ou du surapprentissage.

## Pistes

- **Chiffre pédagogique clé** : la faithfulness de RAGAS est validée à 0,95 sur WikiEval par ses auteurs, mais elle n'atteint que 66,9 % d'exactitude sur HaluBench, chez des tiers qui sont aussi des concurrents. RAGChecker la place derrière son propre outil. Dans GroUSE, plusieurs tests unitaires échouent. Ce contraste fait un bon exercice.
- **UMBRELA face à Clarke & Dietz** : le cas illustre bien l'écart entre l'accord par item et l'accord sur un classement, ainsi que la fragilité en tête de classement et la circularité.
- **ARES et la PPI** : à transposer en atelier avec un juge LLM et environ 150 à 300 annotations humaines, pour obtenir un intervalle de confiance. Le cadre général de la PPI vient d'Angelopoulos et al. (2023), non lu ici.
- **À lire** : la v3 de Clarke & Dietz (janvier 2026) ; AutoNuggetizer (arXiv 2504.15068) ; l'étude UMBRELA à grande échelle de TREC 2024 (arXiv 2411.08275) ; RAG-Zeval (arXiv 2505.22430) ; la figure 3 de GroUSE pour les scores détaillés de RAGAS et DeepEval.

## Cherché sans trouver

- Une évaluation indépendante et chiffrée de **DeepEval**, **TruLens** ou des **évaluateurs Microsoft Foundry / Azure groundedness** face à des jugements humains. Les seules données trouvées sont celles de GroUSE (qualitatives, dans une figure) et de RAGChecker (TruLens et ARES, en answer relevance seulement). Les pages comparatives trouvées sont des guides d'éditeurs, sans validation.
- Les **versions** de RAGAS et DeepEval évaluées : aucune des sources lues (GroUSE, RAGChecker, Lynx) ne les donne.
- La balanced accuracy de GPT-4o sur FaithBench : seul le résumé, qui dit « environ 50 % », a été lu.
- La venue SIGIR 2024 de Thomas et al. : non confirmée sur la page arXiv.
