# D7 : dérive en production, 2e passe (bruit du juge, outils, pratique RAG, AI Act art. 72)

Recherche web du 2026-10-20 : 23 appels d'outils, environ 14 sources consultées.
Classes : **P** = article de recherche (préprint non relu par des pairs sauf mention) ; **D** = documentation officielle d'éditeur ou d'institution ; **B** = blog de praticien ou d'éditeur ; **S** = extrait de moteur de recherche, page non ouverte.

## Constats

### 1. Bruit de mesure d'un juge LLM

1. **Lau 2026 : méthode.** Le papier évalue 5 juges (GPT-4o, GPT-4o-mini, Gemini-2.5-Flash, Claude-Haiku-4.5, Claude-Sonnet-4.5) sur des paires question-réponse issues d'un RAG d'entreprise. Il fait 10 exécutions par modèle, à température 0 et à température 1. Chaque critère (pertinence, exactitude, complétude) est noté de 0 à 1. Le nombre de paires n'est pas indiqué, et le critère « Accuracy » s'appelle aussi « Reliability » dans le tableau 1.
   - Source : « Same Input, Different Scores: A Multi Model Study on the Inconsistency of LLM Judge », F. Lau, arXiv 2603.04417, soumis le 4 févr. 2026. Pages consultées : https://arxiv.org/abs/2603.04417 et https://www.alphaxiv.org/abs/2603.04417.md (2026-10-20).
   - Confiance : moyenne. Classe : P.
2. **Lau 2026 : résultats, uniquement qualitatifs dans le texte.** Les écarts-types n'apparaissent que dans des figures (1 à 4 et 10 à 14), sans valeur numérique dans le texte. Le texte dit trois choses :
   - la variabilité reste importante à température 0 ;
   - la complétude est le critère le plus instable et la pertinence le plus stable ;
   - à température 0, l'écart-type de Gemini tombe à zéro, alors que la baisse de température a un effet « limité ou incohérent » sur les modèles Anthropic.

   Exemple de divergence entre juges : sur la question 21, pour la complétude, Gemini donne 1 et GPT-4o donne 0,5. Les recommandations restent générales : surveiller, parser de façon robuste, combiner humain et LLM. Le papier ne propose **aucun écart minimal détectable**. Il ne faut donc pas citer de chiffre de variance tiré de Lau.
   - Source : même papier.
   - Confiance : moyenne. Classe : P.
3. **Coin Flip Judge (2026).** Deux juges (GPT-4o-mini et GPT-4.1-mini) évaluent 29 tâches réparties en 10 catégories, avec 50 essais identiques par question, en comparaison par paires et en notation directe. Résultats :
   - en comparaison par paires, la préférence s'inverse en moyenne dans **13,6 %** des essais. Pour 28 % des questions, ce taux dépasse 20 %, avec un maximum de 56 % ;
   - en notation directe, les écarts moyens vont de **0,19 à 0,36 sur une échelle de 10**, sans être significatifs en agrégé ;
   - GPT-4o-mini a un biais de première position : la réponse A est majoritaire dans 72 % des cas (p = 0,024) ;
   - les deux juges s'accordent dans 76 % des cas (κ = 0,51) ;
   - un modèle de prompt sémantiquement équivalent change le verdict majoritaire dans 25 % des cas testés ;
   - il faut **en moyenne 11 essais** pour qu'un vote majoritaire retrouve le verdict de référence (calculé sur 50 essais) avec 95 % de probabilité, et **15 essais** pour les questions à forte variance.
   - Source : « The Coin Flip Judge? Reliability and Bias in LLM-as-a-Judge Evaluation », A. Yagubyan, arXiv 2606.13685, soumis le 23 avr. 2026. https://arxiv.org/abs/2606.13685 (consulté 2026-10-20).
   - Confiance : moyenne. Un seul auteur, un seul fournisseur. Classe : P.
4. **Fiabilité sans validité (2026).** L'étude compare 21 juges de 9 fournisseurs sur MT-Bench, JudgeBench et RewardBench : 118 exécutions, environ 541 000 jugements. Résultats :
   - pour deux juges déployés en production, une fiabilité test-retest **supérieure à 0,95** coexiste avec un biais de position **supérieur à 0,10** ;
   - sur MT-Bench, l'accord exact dépasse le kappa de Cohen de 33 à 41 points ;
   - le classement d'un juge varie de **jusqu'à 14 places** d'un benchmark à l'autre.

   La stabilité d'un juge ne prouve donc pas sa justesse. Le papier propose un « Minimum Viable Validation Protocol », non détaillé dans le résumé lu.
   - Source : « Reliability without Validity: A Systematic, Large-Scale Evaluation of LLM-as-a-Judge Models Across Agreement, Consistency, and Bias », Norman, Rivera et Hughes, arXiv 2606.19544, soumis le 17 juin 2026. https://arxiv.org/abs/2606.19544 (consulté 2026-10-20).
   - Confiance : moyenne. Résumé seul. Classe : P.
5. **Exemple de rapport d'incertitude (MÖVE, 2026).** Chaque métrique jugée par LLM a été exécutée 10 fois sur 200 instances. Les intervalles de confiance à 95 % des moyennes ont une largeur de 0,009 à 0,021.
   - Source : « MÖVE: A Holistic LLM Benchmark for the German Public Sector », arXiv 2606.13111. https://arxiv.org/pdf/2606.13111 (consulté 2026-10-20).
   - Confiance : faible. Extrait de recherche, PDF non ouvert. Classe : S.
6. **Changement de version du juge (« phantom regression » ou « phantom win »).** L'article décrit le risque sans le mesurer : son seul chiffre (4,2 → 4,4) est illustratif. Pratiques recommandées :
   - épingler un identifiant de snapshot plutôt qu'un alias ;
   - enregistrer avec chaque score le modèle, la température, le hash du prompt et la version de la grille ;
   - avant de changer de version, faire tourner l'ancien et le nouveau juge sur les mêmes données, puis mesurer l'accord par catégorie ;
   - calibrer chaque semaine contre un juge d'une autre famille (Gwet AC2, corrélations de rang), avec un seuil d'accord fixé à l'avance ;
   - ne jamais tracer de tendance qui traverse un changement de juge.
   - Source : « LLM-as-Judge Drift: When Your Evaluator Upgrades and All Your Numbers Move », Tian Pan, tianpan.co, 23 avr. 2026. https://tianpan.co/blog/2026-04-23-llm-judge-drift-evaluator-upgrade-phantom-regression (consulté 2026-10-20).
   - Confiance : faible à moyenne. Avis de praticien, sans mesure. Classe : B.
7. **Une dérive du juge peut venir de l'outil lui-même.** Dans Langfuse, modifier la définition d'un évaluateur crée une nouvelle version, et les règles actives prennent automatiquement la dernière version. Une série de scores en ligne peut donc changer de juge sans changement côté système évalué.
   - Source : Langfuse Docs, « LLM-as-a-Judge ». https://langfuse.com/docs/evaluation/evaluation-methods/llm-as-a-judge (consulté 2026-10-20).
   - Confiance : élevée. Classe : D.

**Écart minimal détectable : ce que les sources permettent de dire.** Aucune source ne donne de règle établie.
- Les données ci-dessus suggèrent de ne pas interpréter une variation inférieure au bruit test-retest mesuré sur le système lui-même. En notation directe, ce bruit est de l'ordre de 0,2 à 0,4 point sur 10 par item (constat 3).
- Il faut aussi agréger avant de comparer : plusieurs exécutions, environ 10 (constats 3 et 5), et des intervalles de confiance.
- Un blog cité dans un extrait de recherche donne un seuil d'investigation de ± 0,05 sur la moyenne d'un jeu fixe après une mise à jour du juge. Ce chiffre n'est **pas vérifié** (source non ouverte).
- Pour la formation, on recommandera de mesurer d'abord la variabilité sur son propre jeu, en relançant N fois le même jeu, puis d'en déduire l'écart minimal détectable. Ce raisonnement est **dérivé, non sourcé** comme règle.

### 2. Outils de détection de dérive

8. **Evidently (documentation actuelle) : colonnes tabulaires.**
   - Jusqu'à 1 000 observations : test KS pour les numériques, chi² pour les catégorielles, test Z pour les binaires. Il y a dérive si p ≤ 0,05.
   - Au-delà de 1 000 observations : distance de Wasserstein normalisée pour les numériques, Jensen-Shannon pour les catégorielles. Il y a dérive si la distance est ≥ 0,1.
   - La dérive d'un jeu complet se déclare sur une part de colonnes dérivées. La doc donne 50 % « par exemple », sans en faire un défaut confirmé.
   - Source : Evidently Docs, « Data drift » (https://docs.evidentlyai.com/metrics/explainer_drift) et « Customize Data Drift » (https://docs.evidentlyai.com/metrics/customize_data_drift), consultées le 2026-10-20.
   - Confiance : élevée. Classe : D.
9. **Evidently : texte.** La méthode est un classifieur de domaine, qui apprend à distinguer les données de référence des données courantes.
   - Au-delà de 1 000 observations, il y a dérive si le ROC AUC dépasse 0,55.
   - Jusqu'à 1 000 observations, il y a dérive si le ROC AUC dépasse le 95e centile de celui d'un classifieur aléatoire.
   - Pour les LLM, la doc suggère de calculer des **descripteurs de texte** (longueur, etc.) puis d'appliquer les méthodes numériques et catégorielles habituelles.
   - Source : mêmes pages.
   - Confiance : élevée. Classe : D.
10. **Evidently : embeddings.** La page actuelle n'en parle pas. L'ancienne documentation propose 4 méthodes :
    - la méthode par défaut, « model » (classifieur), avec un ROC AUC de 0,55. Avec bootstrap, actif par défaut jusqu'à 1 000 objets, le seuil devient le 95e centile d'un classifieur aléatoire ;
    - la part de composantes dérivées, mesurée par Wasserstein avec un seuil de 0,1 ;
    - la distance ;
    - la MMD.

    Le blog de l'éditeur compare 5 méthodes (euclidienne, cosinus, classifieur, part de composantes, MMD) et recommande le classifieur comme défaut.
    - Source : docs-old.evidentlyai.com, « Embeddings drift parameters » (https://docs-old.evidentlyai.com/user-guide/customization/embeddings-drift-parameters), et le blog « 5 methods to detect drift in ML embeddings » (https://www.evidentlyai.com/blog/embedding-drift-detection).
    - Confiance : moyenne. Ancienne doc, lue via extrait. Classe : S/D.
11. **Arize : embeddings.** La dérive est la **distance euclidienne entre le centroïde de production et le centroïde de référence**. Elle se calcule sur les vecteurs d'origine, pas sur leur projection UMAP. UMAP sert seulement à la visualisation, sur un échantillon de 300 à 2 500 points par jeu. Un moniteur de distance euclidienne se crée dans l'interface ou par l'API Monitors. La doc consultée ne donne **pas de seuil par défaut**.
    - Source : Arize AX Docs, « Embedding Drift », « Embeddings FAQ » et « Embedding & Cluster Analyzer ». https://arize.com/docs/ax/machine-learning/computer-vision/how-to-cv/embedding-drift (consulté 2026-10-20, via extrait).
    - Confiance : moyenne. Classe : S/D.
12. **Microsoft Foundry : Agent Monitoring Dashboard (page du 25 sept. 2026, fonctions en préversion).**
    - Le tableau de bord suit les tokens, la latence, le taux de succès des exécutions, les scores d'évaluateurs sur un **échantillon** de sorties et les résultats de red teaming programmés.
    - Repères indiqués : une latence au-delà de 10 s ou un taux de succès sous 95 % « mérite investigation ».
    - Deux modes d'évaluation récurrente coexistent. Le mode programmé tourne à heure fixe, sur des traces ou sur un **jeu de référence (golden dataset)**. Le mode continu échantillonne le trafic réel, de façon aléatoire ou « intelligente », avec une limite par défaut de **100 exécutions par heure** (`max_hourly_runs`).
    - Des alertes en préversion portent sur la latence, les tokens, les scores d'évaluation et les constats de red teaming. Les seuils par défaut des alertes ne sont pas documentés.
    - Les données sont stockées dans Application Insights.
    - Source : Microsoft Learn, « Monitor agents with the Agent Monitoring Dashboard ». https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard (consulté 2026-10-20).
    - Confiance : élevée. Classe : D.
13. **Langfuse : évaluations en ligne.** Des règles appliquent un juge LLM aux observations : il est recommandé de travailler au niveau de l'observation, le niveau trace étant déprécié. Les règles combinent des filtres sur les observations et sur les traces, et prennent un taux d'échantillonnage dont la valeur par défaut n'est pas documentée. Chaque score est attaché à l'observation, un par évaluateur. Le statut « Delayed » signale une limite de débit du fournisseur, avec un nouvel essai à délai exponentiel. Rien n'est surveillé comme « dérive » en soi : ce sont des scores dans le temps.
    - Source : Langfuse Docs (cf. constat 7).
    - Confiance : élevée. Classe : D.

### 3. Pratique de surveillance RAG en production

14. **Signaux par niveaux de coût.** Les contrôles structurels (conformité au schéma) portent sur 100 % des requêtes. Le juge LLM, plus coûteux, porte sur **1 à 5 % du trafic**.
    - Source : Tian Pan, « Continuous Production Eval: Statistical Quality Monitoring for Live LLM Traffic », 4 mai 2026. https://tianpan.co/blog/2026-05-04-continuous-production-eval-statistical-quality-monitoring-llm-traffic.
    - Confiance : faible. Extrait seulement. Classe : S/B.
15. **Échantillon statistique noté périodiquement par un juge.** State Farm tire régulièrement un échantillon de conversations réelles, le fait noter par un juge LLM et stocke les scores. La taille d'échantillon vise un niveau de confiance de 95 % avec une marge de ± 2 %.
    - Source : State Farm Engineering, « Grading the Machine: Using LLM as a Judge to Monitor AI Agents in Production ». https://engineering.statefarm.com/grading-the-machine-using-llm-as-a-judge-to-monitor-ai-agents-in-production-25a071db9c50. Page en 403, seul l'extrait a été lu.
    - Confiance : faible. Classe : S/B.
16. **Cartes de contrôle (SPC) appliquées aux scores d'un juge.** Un billet de praticien de juillet 2026 place chaque score sur une carte et applique des règles de contrôle. Il ne surveille que la baisse.
    - Source : « I Applied Statistical Process Control to LLM Quality Monitoring », kernel-crush.notion.site.
    - Confiance : faible. Extrait. Classe : S/B.

    Aucun article académique sur ce sujet n'a été trouvé (voir plus bas).

### 4. AI Act, article 72

17. **L'acte d'exécution du 2 février 2026 n'existe plus.** Dans le texte consolidé (version EUR-Lex au 27 juillet 2026), l'article 72(3) prévoit désormais que la Commission, « taking utmost account of the opinion of the Board, shall adopt **guidance, including a template**, on the post-market monitoring plan **by 2 September 2027** ». Le passage est marqué comme modifié par le « Digital Omnibus on AI ». Aucune source n'indique qu'un acte d'exécution ait été adopté avant cette modification.
    - Source : Commission européenne, AI Act Service Desk, « Article 72 ». https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-72 (consulté 2026-10-20).
    - Confiance : élevée. Classe : D, officielle.
18. **Référence de l'omnibus.** Il s'agirait du Règlement (UE) 2026/1744 du 8 juillet 2026, publié au JO le 24 juillet 2026 et en vigueur le 27 juillet 2026. Il reporte les obligations relatives aux systèmes à haut risque.
    - Sources : cabinets et associations (Hunton, Cuatrecasas, ERTICO, Cooley), lus via extraits. La page EUR-Lex https://eur-lex.europa.eu/eli/reg/2026/1744/oj s'est affichée vide. Selon un site de conformité non officiel, les articles 72 et 73 s'appliqueraient au 2 décembre 2027 pour l'annexe III et au 2 août 2028 pour l'annexe I.
    - Confiance : moyenne pour le numéro et les dates, faible pour les dates d'application. Classe : S.

## Pistes
- Lire la section méthode de 2606.19544, et en particulier le « Minimum Viable Validation Protocol » : nombre de répétitions test-retest, métrique, recette concrète pour le module.
- Ouvrir le PDF de Lau (arxiv.org/pdf/2603.04417) pour relever sur les figures les écarts-types par modèle. Sinon, présenter Lau comme une démonstration qualitative.
- Exercice pédagogique fondé sur 2606.13685 : relancer N fois le même jeu, estimer l'écart-type et le taux d'inversion, en déduire l'écart minimal détectable et le nombre d'essais nécessaire (environ 11).
- Vérifier sur EUR-Lex le texte de l'omnibus 2026/1744 (article modifiant l'article 72 et dates d'application de l'article 113 modifié).
- Chercher la page actuelle d'Evidently sur les embeddings, si elle existe, et les seuils des moniteurs Arize (auto-threshold ?).
- NannyML et Datadog : non couverts faute de budget.

## Cherché sans trouver
- Des valeurs numériques de variance dans le texte de Lau 2026 : il n'y en a pas, elles ne figurent que dans les figures.
- Une étude empirique publiée qui **mesure** l'effet d'un changement de version du juge sur les scores et les classements : seuls des blogs décrivent le phénomène.
- Une règle sourcée d'écart minimal détectable pour les scores d'un juge LLM.
- Un article académique sur les cartes de contrôle (SPC) appliquées aux scores d'évaluation de LLM.
- Un seuil par défaut pour le moniteur de distance euclidienne d'Arize ; un taux d'échantillonnage par défaut pour Langfuse ; des seuils par défaut pour les alertes de Foundry.
- Le texte de l'omnibus 2026/1744 sur EUR-Lex (page vide via l'outil).
