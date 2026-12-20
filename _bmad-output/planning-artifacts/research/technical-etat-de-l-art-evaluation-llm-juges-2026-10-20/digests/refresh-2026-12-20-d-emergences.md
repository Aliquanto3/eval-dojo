# Digest refresh-2026-12-20-d-emergences — Nouveautés août-décembre 2026

Consulté le 2026-12-20.

Périmètre : balayage indépendant des nouveautés d'août à décembre 2026 en évaluation d'IA générative. Les éléments déjà connus de la recherche du 2026-10-20 sont exclus, sauf évolution majeure. Les chiffres viennent des résumés et pages consultés, pas des PDF complets, sauf mention contraire.

## Éléments retenus

### 1. La rubrique est une variable : ses défauts font varier le juge, et les juges se trompent ensemble
- **Ce que c'est.** Étude contrôlée sur 4 875 items (240 tâches en chinois), 9 juges LLM et 5 annotateurs humains. Des réécritures cassent une propriété du critère à la fois : critère composé, critère subjectif, contexte retiré, échelle grossie. Une paraphrase sert de témoin.
- **Résultats.** Un critère composé, subjectif ou sans contexte change 4,4, 7,3 et 3,0 points de verdicts de plus que la paraphrase. Critère composé et échelle grossie doublent presque l'erreur du juge face aux humains. La majorité des 9 juges ne retire qu'environ 50 % du désaccord avec les humains, alors que des erreurs indépendantes en retireraient 82 à 89 %. Les juges se trompent donc ensemble. Les humains eux-mêmes changent 8,6 % de leurs verdicts au re-jugement, 2,6 à 3,1 fois plus que les juges relancés.
- **Date.** 2026-12-14.
- **Sérieux.** Code et données publiés (github.com/Chao1208/rubric-as-a-variable). Préprint v1, pas encore relu par des pairs.
- **Thème.** LLM juges (consignes, accord, test-retest, panels de juges).
- **Pourquoi cela compte.** Plusieurs méthodes deviennent enseignables. On peut faire un exercice de réécriture de rubrique avec effet mesurable. On peut aussi casser l'idée qu'un panel de juges corrige les erreurs d'un juge seul. Enfin, l'étude donne un chiffre de bruit humain à opposer au bruit du juge. Elle recommande cinq votes humains par item sur un échantillon pour estimer l'erreur commune du panel.
- **Source.** « Rubric-as-a-Variable: A Large-Scale Controlled Study of Rubric Design Properties and LLM-Judge Reliability », arXiv 2612.22475 [190]. Éditeur : arXiv (Li et al.). Consulté le 2026-12-20. Confiance : haute sur l'existence et les chiffres du résumé ; moyenne sur la portée hors chinois. Classe : primaire.

### 2. Valider un juge en vérifiant d'abord la « règle » humaine : sélection, alerte, refus ou abstention
- **Ce que c'est.** Cadre en trois étapes. On audite d'abord le benchmark humain comme une règle de mesure (modèle de Rasch ordonné à plusieurs facettes). On calibre ensuite chaque juge sur cette règle avec des seuils propres. On teste enfin la fidélité hors échantillon au niveau des systèmes, notamment par la distance EMD entre distributions. Le cadre peut refuser de produire un classement quand le benchmark humain ne le permet pas.
- **Résultats.** Les prédictions calibrées améliorent l'EMD dans 111 cas sur 135 (couples juge et dimension). Les échecs se concentrent là où l'audit avait déjà signalé un problème. Jeux de données : SummEval, HiTZ-BASSE, HANNA.
- **Date.** Poster NeurIPS 2026 (session du 2026-12-09, site de Paris).
- **Sérieux.** Accepté à NeurIPS 2026, piste « Evaluation and Datasets ». Code publié (github.com/adriangh-ai/TheRulerAndTheJudge).
- **Thème.** Validation des juges face aux humains.
- **Pourquoi cela compte.** C'est une méthode à enseigner à côté de l'alt-test et des coefficients κ, π et α. Une bonne corrélation peut cacher une échelle compressée. Le benchmark humain doit être audité avant de servir de vérité. Le cadre utilise SummEval, déjà présent dans le projet.
- **Sources.** « The Ruler and the Judge: Benchmark-Conditional Evaluation of LLM-as-a-Judge », NeurIPS 2026 [191] ; page de la piste NeurIPS 2026 Paris [192]. Consultés le 2026-12-20. Confiance : haute. Classe : primaire.

### 3. Le harnais fait partie de la mesure : règles de rapport pour l'évaluation d'agents
- **Ce que c'est.** Guide de Hugging Face sur les évaluations agentiques. Il cite un audit de Terminal-Bench : à modèle fixe, changer seulement le harnais fait varier l'exactitude jusqu'à 29,9 points. Un billet compagnon exécute un benchmark d'agents entièrement sur le Hub (Harbor, HF Jobs). Sur ce banc, GLM-5.3-Flash obtient 0,273 avec le harnais Terminus-2 et 0,152 avec Codex.
- **Règles proposées.** Épingler la version du harnais et le fournisseur du modèle. Lancer une solution de référence (oracle) et un agent qui ne fait rien avant les vrais essais. Choisir pass@k ou pass^k selon la décision à prendre. Donner des erreurs types groupées par tâche, plus le coût et la durée. Publier aussi les traces en échec.
- **Dates.** 2026-11-23 (guide) et 2026-11-28 (exécution sur le Hub).
- **Sérieux.** Auteurs de Hugging Face (Ghosh, Burtenshaw, Solaiman ; Rogge). Code et résultats publics (OpenEvals/ple-harbor-results). L'audit Terminal-Bench est cité, pas lu.
- **Thème.** Évaluation d'agents ; protocole.
- **Pourquoi cela compte.** On obtient une liste de contrôle de protocole prête à enseigner. Le cas « même modèle, deux harnais, deux classements » se prête bien à un exercice de jugement.
- **Sources.** « Agentic evals » [193] ; « Evaluating agents entirely on the Hub » [194]. Éditeur : Hugging Face. Consultés le 2026-12-20. Confiance : haute sur le contenu des billets ; moyenne sur le chiffre de 29,9 points, cité de seconde main. Classe : primaire.

### 4. Nouveaux biais de juge : la forme de l'échelle et son sens changent les notes
- **Ce que c'est.** Une première étude définit la « topologie de notation » : largeur de l'échelle, granularité, décalage, symétrie, bornes. Ces choix modifient les notes, la calibration et la robustesse des juges. Les échelles décalées ou étroites causent les plus grands écarts. Une seconde étude, de la même équipe, inverse le sens des ancres sans changer les critères. Elle trouve des violations répandues de la fidélité sémantique (5 benchmarks, 7 juges). Elle propose de moyenner les deux sens d'ancrage.
- **Date.** 2026-11-19 pour les deux études.
- **Sérieux.** La seconde est acceptée à EACL 2027 Findings. Aucun code annoncé. Les résumés ne donnent pas de chiffres.
- **Thème.** Biais des juges (au-delà de la position, de la longueur et de l'auto-préférence).
- **Pourquoi cela compte.** On peut ajouter une famille de biais au cours, avec un exercice simple : inverser l'échelle 1-5 et mesurer l'écart. Ce test sert de contrôle de robustesse d'une consigne.
- **Sources.** « Same Judgement, Different Scores: Numerical Scoring Topology in LLM-as-a-Judge Evaluation », arXiv 2611.26077 [195] ; « Rubric Semantics or Numerical Priors? Auditing Scale-Direction Bias in LLM Judges », arXiv 2611.25588 [196]. Consultés le 2026-12-20. Confiance : moyenne (résumés seulement). Classe : primaire.

### 5. La dérive du juge devient un problème de maintenance et de certification
- **Ce que c'est.** Une première étude pose la question de la certification d'une nouvelle version de modèle avec un juge LLM qui dérive. Ses auteurs proposent un certificateur séquentiel (« portfolio vigilance »). L'historique des erreurs du juge y guide seulement l'endroit où l'on collecte des étiquettes. Il ne fonde jamais la validité. Une seconde étude, PromptOps, définit la dérive du juge comme la perte d'alignement avec la politique humaine visée quand le flux de cas change, même sans changement de modèle. Elle recalibre la consigne du juge en boucle fermée (GEPA, SIMBA, synthèse de rubrique, choix d'exemples).
- **Résultats.** Le certificateur demande 0,63 à 0,79 fois les étiquettes d'un moniteur PPI apparié quand la rubrique du juge change, sans fausse certification observée. Pour PromptOps, aucun algorithme ni aucun calendrier de mise à jour ne gagne partout.
- **Dates.** 2026-09-26 (certification) ; 2026-11-04 (PromptOps).
- **Sérieux.** Préprints. La première étude est soumise à ICLR 2027 selon une source secondaire. Pas de code annoncé.
- **Thème.** Suivi en production ; dérive du juge et du fournisseur.
- **Pourquoi cela compte.** La dérive du juge était dans la recherche, sans outillage. Ces deux études donnent deux méthodes à montrer. La première sert pour une décision de mise en production avec peu d'étiquettes, et prolonge ARES/PPI. La seconde sert pour maintenir une consigne de juge dans la durée.
- **Sources.** « When Can Old Evaluations Certify a New Model? Label-Efficient Release Decisions under Evaluator Drift », arXiv 2609.32267 [197] ; « PromptOps: Iterative Prompt Optimization for LLM-as-a-Judge Systems », arXiv 2611.07123 [198]. Consultés le 2026-12-20. Confiance : moyenne. Classe : primaire.

### 6. Consolidation du marché : OpenAI ferme Evals et le fine-tuning en libre-service, Patronus retire sa plateforme
- **Ce que c'est.** La page des dépréciations d'OpenAI liste les fermetures suivantes. L'API Evals, son tableau de bord, Datasets, l'optimiseur de prompt et les graders d'évaluation ferment le 2026-11-30 (avis du 2026-06-03). Le remplacement indiqué est Promptfoo. Le fine-tuning en libre-service (API et tableau de bord) ferme le 2026-12-15 (avis du 2026-05-07). Les modèles déjà affinés restent utilisables. De son côté, Patronus AI déclare retirées sa plateforme d'évaluation, son API, ses SDK et les juges Lynx, GLIDER et Percival. L'entreprise se décrit désormais comme un laboratoire de données d'entraînement et d'environnements d'apprentissage par renforcement.
- **Dates.** Fermetures effectives entre le 2026-11-30 et le 2026-12-15. La date de retrait chez Patronus n'est pas indiquée.
- **Sérieux.** Pages officielles des deux éditeurs.
- **Thème.** Outils d'évaluation ; fine-tuning ; dérive du fournisseur.
- **Pourquoi cela compte.** C'est une contrainte directe. Un module qui s'appuierait sur les Evals ou le fine-tuning d'OpenAI, ou sur Lynx, est périmé. C'est aussi un cas d'école de risque fournisseur : l'outil d'évaluation lui-même peut disparaître. La recommandation d'OpenAI renforce Promptfoo dans la liste d'outils. Il faut vérifier quelles sources du module fine-tuning citent ces services.
- **Sources.** OpenAI, « Deprecations » [199] ; Patronus AI, documentation [200]. Consultés le 2026-12-20. Confiance : haute pour OpenAI ; haute pour le retrait chez Patronus, basse pour sa date. Classe : primaire.

### 7. En post-entraînement, le gain mesuré dépend souvent de la règle de mesure
- **Ce que c'est.** Audit d'un agent industriel et de sa chaîne de post-entraînement. Les conclusions initiales se sont inversées une fois l'instrument audité. L'étude décrit quatre défauts récurrents : critère de notation, attribution des étiquettes, fenêtre d'observation et étiquettes de référence instables.
- **Résultats.** Assouplir le critère fait passer les réussites de 127 à 168 sur 213 items. Réviser la rubrique d'arbitrage inverse 46,8 % de 760 votes appariés. Deux adaptateurs LoRA qui ne diffèrent que par la version de rubrique divergent sur 74,8 % des items réservés, contre 4,6 % pour un simple changement de graine.
- **Date.** 2026-12-10.
- **Sérieux.** Préprint de 35 pages, étude de cas unique, pas de code.
- **Thème.** Données et évaluation pour le fine-tuning.
- **Pourquoi cela compte.** On peut enseigner l'audit de l'instrument avant toute lecture de score. Les auteurs proposent aussi de rapporter une exactitude comme un « accord avec la règle active ».
- **Source.** « When the Gain Is in the Ruler… », arXiv 2612.16742 [201]. Consulté le 2026-12-20. Confiance : moyenne (un seul cas industriel). Classe : primaire.

### 8. Rubriques comme récompense : le choix du juge et la structure de ses erreurs façonnent le modèle entraîné
- **Ce que c'est.** Première étude : avec une rubrique fixe, la seule identité du juge (cinq juges testés) disperse fortement les résultats d'entraînement d'un modèle Qwen3-4B. Une moyenne naïve des juges ne bat pas le meilleur juge seul. Les auteurs proposent RaRE : récompense pondérée par la confiance du juge et retrait des cas de fort désaccord. Seconde étude, une synthèse de 58 travaux sur le bruit des vérificateurs : la structure d'une erreur compte plus que son taux. Les faux positifs que la politique peut apprendre à déclencher sont les plus dangereux.
- **Dates.** 2026-10-15 (RaRE) ; 2026-10-13 (synthèse, acceptée à AISSA 2026).
- **Sérieux.** Code RaRE publié (github.com/michael-tyl/RaRE). La synthèse propose un protocole de rapport.
- **Thème.** Fine-tuning ; LLM juges.
- **Pourquoi cela compte.** Le juge sert aussi de récompense d'entraînement. Ses biais passent alors dans les poids du modèle. Ce lien entre les modules juges et fine-tuning manquait. Exercice possible : classer les erreurs d'un vérificateur en aléatoires ou exploitables.
- **Sources.** « Judging the Judges: Confidence and Disagreement in Rubrics as Rewards », arXiv 2610.21179 [202] ; « Checking the Checkers: A Synthesis of Verifier Noise and Robustness in RLVR », arXiv 2610.17824 [203]. Consultés le 2026-12-20. Confiance : moyenne. Classe : primaire.

### 9. Recherche documentaire agentique : localiser l'agent qui introduit l'erreur de citation
- **Ce que c'est.** Méthode qui teste chaque appel d'agent d'un système de « deep research » contre ses propres entrées. Elle classe les erreurs en quatre types : hallucination, recours non cité à une entrée, sortie non citée, citations insuffisantes.
- **Résultats.** Dans AI-Q, 84,7 % des erreurs du rapport final naissent dans l'orchestrateur. Environ 31 % de ces erreurs sont des hallucinations, le reste des fautes de citation. Deux interventions simples gagnent 5 points de rappel de citation.
- **Date.** 2026-08-25.
- **Sérieux.** Accepté au congrès principal d'EMNLP 2026. Auteurs de Bar-Ilan et d'UNC (Dagan, Bansal). Code publié.
- **Thème.** Évaluation du RAG et de la recherche documentaire par IA ; traces d'agents.
- **Pourquoi cela compte.** Cela prolonge l'évaluation du RAG « bout en bout » vers les systèmes à plusieurs agents. La taxonomie à quatre types se prête bien à un exercice d'annotation de traces.
- **Source.** « Who is the Agent to Blame? Localizing Faithfulness and Citation Mistakes in Agentic Deep Research », arXiv 2608.24306 [204]. Consulté le 2026-12-20. Confiance : haute. Classe : primaire.

### 10. Simulation d'utilisateurs calibrée sur les résultats, pas seulement sur le style
- **Ce que c'est.** Les simulateurs actuels imitent le style des vrais utilisateurs, mais pas leurs taux de succès ni leurs échecs. CUE encode des sessions réelles et en tire des personas qui guident le LLM simulateur, sans entraînement. Sur τ²-Bench, il reproduit mieux les modes d'échec et les taux de succès réels.
- **Date.** 2026-10-01.
- **Sérieux.** Préprint (Kantharuban, Mueller). Aucun chiffre dans le résumé, pas de code annoncé.
- **Thème.** Évaluation d'agents ; simulation d'utilisateurs.
- **Pourquoi cela compte.** La simulation d'utilisateurs est déjà connue. Le nouveau critère à enseigner est sa validation par les résultats : un simulateur trop coopératif gonfle le succès de l'agent.
- **Source.** « CUEing User Simulators: Calibrated User Embeddings for Multi-Turn Benchmarking », arXiv 2610.02460 [205]. Consulté le 2026-12-20. Confiance : moyenne. Classe : primaire.

### 11. Transect (UK AISI) : relire de longues traces d'agents avec des juges dont on voit les désaccords
- **Ce que c'est.** Outil open source construit sur Inspect Scout. Il transforme une trace d'agent en rapport interactif : frise par tour, activité étiquetée par des juges LLM, tokens, lancements de sous-agents. Chaque étiquette renvoie au passage de la trace. L'outil montre où des jugements répétés ou plusieurs juges divergent.
- **Date.** 2026-10-07.
- **Sérieux.** Publié par l'institut public britannique (AISI), avec Meridian Labs. Dépôt github.com/AI-Safety-Institute/transect. Licence non indiquée sur la page.
- **Thème.** Revue humaine de traces ; juges.
- **Pourquoi cela compte.** C'est un outil à évaluer pour l'atelier de lecture de traces. Il illustre un bon principe : afficher le désaccord entre juges plutôt qu'un score unique.
- **Sources.** AISI, « Transect: Making large-scale agentic evaluations easier to understand » [206] ; liste du blog AISI [207]. Consultés le 2026-12-20. Confiance : haute. Classe : primaire.

### 12. optstop (UK AISI) : arrêt optimal bayésien des essais d'évaluation
- **Ce que c'est.** Paquet Python open source pour Inspect. Il arrête l'échantillonnage quand l'intervalle crédible est assez étroit ou quand l'estimation s'est stabilisée. Il utilise un modèle bayésien hiérarchique (répétitions dans une tâche, tâches dans un groupe) et demande plus de données sous 1 % de succès.
- **Résultats.** Il économise 57 à 97 % des essais prévus sur neuf configurations, sans changer les estimations (MATH, GPQA Diamond, WritingBench). L'adoption peut être progressive : contrôle a posteriori, mode fantôme, puis arrêt en direct.
- **Date.** 2026-08-27.
- **Sérieux.** AISI ; article associé présenté en atelier ICML 2026 selon une source secondaire. Pas encore sur PyPI.
- **Thème.** Pipelines d'évaluation ; protocole et coût ; bruit de mesure.
- **Pourquoi cela compte.** On peut enseigner la question « combien de répétitions faut-il ? » avec un outil concret. Cela relie le bruit test-retest au budget d'évaluation.
- **Source.** AISI, « Optimal stopping: spending evaluation compute where it counts » [208]. Consulté le 2026-12-20. Confiance : haute. Classe : primaire.

### 13. Plateformes : annotation humaine de traces et rubriques tirées de jeux de référence (Microsoft Foundry, Google agent-eval)
- **Microsoft Foundry (Ignite, 17-20 novembre 2026).** L'évaluation multi-tours et Insights (regroupement des échecs vus en production) sont disponibles. L'annotation humaine des traces, avec constitution de jeux de référence (« golden »), est en préversion. Des évaluateurs à rubrique sont générés depuis ces jeux. Agent Optimizer teste des correctifs contre les évaluations ; son statut diffère selon les sources (disponible ou préversion).
- **Google agent-eval (2026-10-15).** Boîte à outils open source : traces OpenTelemetry (conventions OpenInference), scénarios multi-tours, contrôles déterministes, rubriques de juge binaires (réussite ou échec), rapport HTML, seuils en CI.
- **Sérieux.** Annonces d'éditeurs, donc en partie marketing. L'apport vérifiable est le flux « traces → annotation humaine → jeu de référence → rubrique ».
- **Thème.** Pipelines ; revue humaine ; suivi en production ; outils.
- **Pourquoi cela compte.** Ce flux devient standard chez les fournisseurs cloud. Il recoupe la méthode Husain/Shankar et l'examen AI-300. Une question de jugement à enseigner : une rubrique générée depuis un jeu de référence doit encore être validée contre des humains (voir éléments 1 et 2).
- **Sources.** Microsoft, « Ignite 2026 Book of News » [209] ; Google Developers Blog, « Evaluating AI agents: moving past the vibe check » [210]. Consultés le 2026-12-20. Confiance : moyenne (statuts à confirmer sur Microsoft Learn). Classe : primaire (annonce).

### 14. ATIF v2.0 : un format ouvert pour les trajectoires d'agents
- **Ce que c'est.** L'Agent Trajectory Interchange Format, du projet Harbor, donne une structure commune aux traces d'agents : prompts, réponses, appels d'outils et résultats. La v2.0, co-écrite avec Google, regroupe chaque action en un enregistrement et relie sous-agents, reprises et embranchements. Elle ajoute la diffusion en flux résistante aux plantages et un schéma SQL.
- **Date.** 2026-12-18.
- **Traction.** Selon l'annonce, plus de 30 harnais l'écrivent. NVIDIA NeMo, Arize Phoenix et Letta le lisent. Kaggle Benchmarks prend en charge Harbor. Licence Apache 2.0, évolution par RFC publiques.
- **Thème.** Évaluation d'agents ; traces.
- **Pourquoi cela compte.** Ce format peut servir aux traces d'exercice de l'application et éviter un format maison. Les conventions OpenTelemetry GenAI restent en statut « Development » (voir signaux écartés).
- **Source.** Google Open Source Blog, « One open format for AI agent trajectories: why we're building ATIF v2.0 with Harbor » [211]. Consulté le 2026-12-20. Confiance : moyenne (adoption déclarée par les auteurs). Classe : primaire.

### 15. Normes : première norme harmonisée de l'AI Act (EN 18286) et ISO/IEC TS 42119-3 sur la vérification et la validation
- **EN 18286:2026.** Système de management de la qualité pour l'AI Act. Sa référence est publiée par la Commission le 2026-10-14 (décision d'exécution (UE) 2026/2274). Les processus du cycle de vie incluent la vérification et la validation. La stratégie de conformité couvre la surveillance après mise sur le marché.
- **ISO/IEC TS 42119-3:2026.** Analyse de vérification et validation des systèmes d'IA (méthodes formelles, simulation, évaluation). Elle serait publiée le 2026-12-02 selon un catalogue tiers. La page ISO n'a pas pu être lue (erreur 403).
- **Thème.** Contraintes réglementaires et normatives ; suivi en production.
- **Pourquoi cela compte.** On peut citer ces normes dans le module « suivi en production », sans en faire le cœur : le texte complet est payant et n'a pas été lu. Ces normes recoupent le groupe B de la revérification (AI Act).
- **Sources.** Orrick, « First Harmonised Technical Standard Published Under the EU AI Act » (2026-10-27) [212] ; Genorma, fiche ISO/IEC TS 42119-3:2026 [213]. Consultés le 2026-12-20. Confiance : moyenne pour EN 18286 (cabinet d'avocats) ; basse pour la date de 42119-3. Classe : secondaire.

## Signaux faibles écartés

- Certification Google Cloud Professional Agentic Architect (2026-11-12). L'évaluation n'y est qu'un domaine sur cinq, sans méthode nommée [214].
- « From Judgment Quality to Downstream Utility » (2026-09-29). La qualité d'un juge et son utilité aval divergent. L'idée est utile mais recoupe les éléments 7 et 8 [215].
- Conscience d'être évalué (EvalDetectBench et autres). EvalDetectBench a été soumis le 2026-06-08, hors fenêtre. Le sujet concerne surtout la sécurité des modèles de pointe [216].
- NIST AI 800-2 (pratiques d'évaluation automatique par benchmark). C'est toujours un projet initial de janvier 2026, sans version finale trouvée [217].
- Every Eval Ever et Evaluation Cards (EvalEval Coalition). Publiés en juin 2026, hors fenêtre, vus seulement en résultats de recherche.
- AWS Bedrock AgentCore Evaluations. Disponible depuis mars 2026, hors fenêtre.
- Digital Omnibus de l'AI Act (accord de mai 2026, report des règles à haut risque). Hors fenêtre, et traité par le groupe B.
- Conventions OpenTelemetry `gen_ai.evaluation.result`. Toujours en statut « Development » ; seulement une source tierce de juillet 2026.
- MobileJudgeBench (2026-08, v2 2026-11). Juges pour agents mobiles, trop spécialisé.
- Articles comparatifs d'éditeurs (Future AGI, Morph, evalshift, Medium) et « guides 2026 » de sites peu fiables. Marketing, parfois contredits par les sources officielles.
- Billets d'Anthropic de décembre 2026 sur les évaluateurs indépendants. Vus seulement via des sources secondaires, et hors du champ de la formation.

## Sources

[190] Li et al., « Rubric-as-a-Variable: A Large-Scale Controlled Study of Rubric Design Properties and LLM-Judge Reliability », arXiv 2612.22475, 2026-12-14. https://arxiv.org/abs/2612.22475
[191] Ghajari, Benito-Santos, Fresno, « The Ruler and the Judge: Benchmark-Conditional Evaluation of LLM-as-a-Judge », poster NeurIPS 2026. https://neurips.cc/virtual/2026/poster/139474
[192] NeurIPS 2026 Paris, « Evaluations & Datasets ». https://neurips.cc/virtual/2026/loc/paris/events/evaluations-datasets-2026
[193] Ghosh, Burtenshaw, Solaiman, « Agentic evals », Hugging Face, 2026-11-23. https://huggingface.co/blog/agentic-evals
[194] Rogge, « Evaluating agents entirely on the Hub », Hugging Face, 2026-11-28. https://huggingface.co/blog/agent-evals-on-the-hub
[195] Kim et al., « Same Judgement, Different Scores: Numerical Scoring Topology in LLM-as-a-Judge Evaluation », arXiv 2611.26077, 2026-11-19. https://arxiv.org/abs/2611.26077
[196] Kim et al., « Rubric Semantics or Numerical Priors? Auditing Scale-Direction Bias in LLM Judges », arXiv 2611.25588, 2026-11-19. https://arxiv.org/abs/2611.25588
[197] Mondal et al., « When Can Old Evaluations Certify a New Model? Label-Efficient Release Decisions under Evaluator Drift », arXiv 2609.32267, 2026-09-26. https://arxiv.org/abs/2609.32267
[198] Kleinkop et al., « PromptOps: Iterative Prompt Optimization for LLM-as-a-Judge Systems », arXiv 2611.07123, 2026-11-04. https://arxiv.org/abs/2611.07123
[199] OpenAI, « Deprecations ». https://developers.openai.com/api/docs/deprecations
[200] Patronus AI, documentation (avis de retrait). https://docs.patronus.ai/
[201] Xin, Chen, « When the Gain Is in the Ruler: Criteria, Sampling, and Models… », arXiv 2612.16742, 2026-12-10. https://arxiv.org/abs/2612.16742
[202] Liu, Harrington, Darrell, Bai, « Judging the Judges: Confidence and Disagreement in Rubrics as Rewards », arXiv 2610.21179, 2026-10-15. https://arxiv.org/abs/2610.21179
[203] Gupta, Joshi, « Checking the Checkers: A Synthesis of Verifier Noise and Robustness in RLVR », arXiv 2610.17824, 2026-10-13. https://arxiv.org/abs/2610.17824
[204] Hirsch et al., « Who is the Agent to Blame? Localizing Faithfulness and Citation Mistakes in Agentic Deep Research », arXiv 2608.24306, 2026-08-25 (EMNLP 2026). https://arxiv.org/abs/2608.24306
[205] Kantharuban, Mueller, « CUEing User Simulators: Calibrated User Embeddings for Multi-Turn Benchmarking », arXiv 2610.02460, 2026-10-01. https://arxiv.org/abs/2610.02460
[206] UK AISI, « Transect: Making large-scale agentic evaluations easier to understand », 2026-10-07. https://www.aisi.gov.uk/blog/transect-making-large-scale-agentic-evaluations-easier-to-understand
[207] UK AISI, blog (liste des billets). https://www.aisi.gov.uk/blog
[208] UK AISI, « Optimal stopping: spending evaluation compute where it counts », 2026-08-27. https://www.aisi.gov.uk/blog/optimal-stopping-spending-evaluation-compute-where-it-counts
[209] Microsoft, « Microsoft Ignite 2026 Book of News ». https://news.microsoft.com/events/ignite/2026/book-of-news/
[210] Selbie et al., « Evaluating AI agents: moving past the vibe check », Google Developers Blog, 2026-10-15. https://developers.googleblog.com/evaluating-ai-agents-moving-past-the-vibe-check/
[211] Braga, Bleigh, Shaw, Chen, « One open format for AI agent trajectories: why we're building ATIF v2.0 with Harbor », Google Open Source Blog, 2026-12-18. https://opensource.googleblog.com/2026/12/one-open-format-for-ai-agent-trajectories-why-were-building-atif-v2-0-with-harbor.html
[212] Orrick, « First Harmonised Technical Standard Published Under the EU AI Act », 2026-10-27. https://www.orrick.com/en/Insights/2026/10/First-Harmonised-Technical-Standard-Published-Under-the-EU-AI-Act
[213] Genorma, « ISO/IEC TS 42119-3:2026 ». https://genorma.com/en/standards/iso-iec-ts-42119-3-2026
[214] Google Cloud, « Google Cloud Agentic Architect certification: don't just prompt AI, design it », 2026-11-12. https://cloud.google.com/blog/topics/training-certifications/google-cloud-agentic-architect-certification-dont-just-prompt-ai-design-it
[215] Zhang et al., « From Judgment Quality to Downstream Utility: Rethinking LLM-as-a-Judge for Open-Ended Tasks », arXiv 2609.37145, 2026-09-29. https://arxiv.org/abs/2609.37145
[216] Li et al., « EvalDetectBench: A Benchmark for Measuring Evaluation Awareness in Frontier Language Models », arXiv 2609.01611, soumis le 2026-06-08. https://arxiv.org/abs/2609.01611
[217] NIST CAISI, « Guidelines ». https://www.nist.gov/caisi/guidelines

## Angles non couverts

- **Jeux de données en français.** Aucun nouveau jeu d'évaluation trouvé dans la fenêtre. La dernière mise à jour vue pour compar:IA date de juin 2026. Un balayage de TALN 2026 et de l'ACL Anthology reste à faire.
- **Actes complets.** Pas de balayage systématique des actes d'EMNLP 2026 ni de NeurIPS 2026 : seuls 100 000 des 287 000 caractères de la page de la piste ont été lus.
- **Journaux de version des éditeurs.** Ceux de LangSmith, Braintrust, Arize, Langfuse et Databricks n'ont pas été lus. Aucune annonce datée de la fenêtre n'est ressortie des recherches.
- **Laboratoires.** Pas de billets primaires trouvés chez Anthropic, OpenAI, Google DeepMind ou AI2 sur la méthode d'évaluation dans la fenêtre. Les éléments d'Anthropic n'ont été vus que via des sources secondaires.
- **Normes en cours.** Statut des projets CEN-CENELEC prEN 18228 (risques) et prEN 18284 (qualité des données), et des parties 7 (red teaming) et 8 (GenAI texte à texte) d'ISO/IEC 42119 : non vérifié dans la fenêtre.
- **Traction sur GitHub.** Étoiles, téléchargements et forks des dépôts cités non mesurés.
- **Chiffres.** Ils viennent des résumés arXiv et des billets. Les PDF complets n'ont pas été lus.
