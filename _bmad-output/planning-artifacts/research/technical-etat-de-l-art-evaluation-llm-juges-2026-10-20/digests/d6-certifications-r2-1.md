# D6 — Certifications avec examen surveillé couvrant l'évaluation d'IA générative (tour 2, lot 1)

Recherche web du 2026-10-20. Toutes les affirmations ci-dessous viennent de pages consultées ce jour. Classes : **O** = page officielle de l'organisme, **S** = source secondaire (blog, préparateur d'examen). Confiance : haute / moyenne / basse.

## Constats

### Microsoft

1. **AI-103 « Developing AI Apps and Agents on Azure »** mène à la certification *Microsoft Certified: Azure AI Apps and Agents Developer Associate*. Les compétences mesurées datent du 16 avril 2026. Domaines : Plan and manage an Azure AI solution (25–30 %), Implement generative AI and agentic solutions (30–35 %), Computer vision (10–15 %), Text analysis (10–15 %), Information extraction (10–15 %). Aucun domaine n'est consacré à l'évaluation : elle est répartie en items. Items qui portent sur l'évaluation :
   - « Evaluate models and apps, including detecting fabrications, relevance, quality, and safety » ;
   - « Integrate monitoring into deployed agents, evaluate agent behavior, and perform error analysis » ;
   - « Apply responsible AI instrumentation, including evaluators, safety evaluations, and explanation tooling » ;
   - « Monitor model performance, drift, safety events, and grounding quality » et « Monitor data ingestion quality, search index health, and relevance performance » ;
   - « Implement model reflection, chain-of-thought evaluations, and self-critique loops » ;
   - « Set up observability by implementing tracing, token analytics, safety signals, and latency breakdowns ».

   Score minimal 700. La certification expire chaque année et se renouvelle par une évaluation en ligne gratuite.
   — Source : « Study guide for Exam AI-103 », https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-103 — Microsoft — ms.date 2026-03-31, mise à jour 2026-10-15 — consulté 2026-10-20 — confiance haute — O.

2. **AI-103, modalités** : examen surveillé de 120 minutes via Pearson VUE. Langues : anglais, chinois simplifié et traditionnel, **français**, allemand, japonais, coréen, italien, portugais (Brésil) et espagnol. Le prix dépend du pays où l'examen est passé : le montant pour la France n'est pas affiché sur la page.
   — Source : « Microsoft Certified: Azure AI Apps and Agents Developer Associate », https://learn.microsoft.com/en-us/credentials/certifications/exams/ai-103/ — Microsoft — mise à jour 2026-08-11 — consulté 2026-10-20 — confiance haute — O.

3. **Retrait d'AI-102 le 30 juin 2026**, avec AI-103 comme remplaçant. Le bêta d'AI-103 aurait été annoncé vers le 21 avril 2026.
   — Source : résultats agrégés d'une recherche (DEV Community, vladtalkstech.com, Microsoft Q&A), non vérifiés sur la page officielle des retraits — consulté 2026-10-20 — confiance moyenne — S.

4. **AI-300 « Operationalizing Machine Learning and Generative AI Solutions »** mène à la certification *Microsoft Certified: Machine Learning Operations Engineer Associate*. C'est l'examen Microsoft centré sur le GenAIOps. Domaines : MLOps infrastructure (15–20 %), ML model lifecycle (25–30 %), GenAIOps infrastructure (20–25 %), **Implement generative AI quality assurance and observability (10–15 %)**, Optimize generative AI systems (10–15 %).
   - Items d'évaluation : « Create test datasets and data mapping for comprehensive model evaluation » ; « Implement AI quality metrics, including groundedness, relevance, coherence, and fluency » ; « Configure risk and safety evaluations for harmful content detection » ; « Set up automated evaluation workflows by using built-in and custom evaluation metrics ».
   - Domaine optimisation : « Evaluate and improve RAG system performance by using relevance metrics and A/B testing frameworks » ; « Create and manage synthetic data for fine-tuning » ; « Monitor and optimize fine-tuned model performance ».
   - Domaine MLOps : « Create prompt variants and compare performance across different prompts ».

   L'évaluation compte donc pour 10–15 % directs, plus une partie des 10–15 % du domaine d'optimisation.
   — Source : « Study guide for Exam AI-300 », https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-300 — Microsoft — ms.date 2026-02-18, mise à jour 2026-10-15 — consulté 2026-10-20 — confiance haute — O.

5. **AI-300, modalités** : examen surveillé de 120 minutes. Langue : **anglais seulement**. Le prix dépend du pays. La page a été mise à jour le 07/10/2026 et ne signale plus de bêta. Des sources secondaires indiquent un bêta lancé en mars 2026 et un remplacement de DP-100.
   — Source : « Microsoft Certified: Machine Learning Operations Engineer Associate », https://learn.microsoft.com/en-us/credentials/certifications/exams/ai-300/ — Microsoft — mise à jour 2026-10-07 — consulté 2026-10-20 — confiance haute (langue, durée) / basse (bêta, DP-100 : S).

### AWS

6. **AWS Certified Generative AI Developer – Professional (AIP-C01)**. Domaines : D1 FM Integration, Data Management and Compliance (31 %), D2 Implementation and Integration (26 %), D3 AI Safety, Security and Governance (20 %), D4 Operational Efficiency and Optimization (12 %), **D5 Testing, Validation and Troubleshooting (11 %)**. 65 questions notées et 10 non notées, score minimal de 750 sur 1000.
   — Source : « AWS Certified Generative AI Developer - Professional (AIP-C01) » (exam guide), https://docs.aws.amazon.com/aws-certification/latest/ai-professional-01/ai-professional-01.html — AWS — date non affichée — consulté 2026-10-20 — confiance haute — O.

7. **AIP-C01, tâche 5.1 « Implement evaluation systems for GenAI »** : c'est l'objectif officiel le plus détaillé trouvé sur l'évaluation. Neuf compétences :
   - métriques de pertinence, d'exactitude factuelle, de cohérence et de fluidité ;
   - Amazon Bedrock Model Evaluations, tests A/B et canary, évaluation multi-modèles, rapport latence/qualité ;
   - retours utilisateurs, notation des sorties et workflows d'annotation ;
   - évaluation continue, tests de régression des sorties et portes de qualité automatisées ;
   - **« RAG evaluation, automated quality assessment with LLM-as-a-Judge techniques, human feedback collection interfaces »** ;
   - tests de qualité de la recherche (relevance scoring, context matching) ;
   - évaluation d'agents (taux de complétion des tâches, efficacité des outils, Amazon Bedrock Agent evaluations, qualité du raisonnement en plusieurs étapes) ;
   - rapports aux parties prenantes ;
   - validation au déploiement (taux d'hallucination, dérive sémantique).

   La tâche 5.2 couvre le dépannage : fenêtre de contexte, chunking, prompts, recherche.
   — Source : « Content Domain 5: Testing, Validation, and Troubleshooting », https://docs.aws.amazon.com/aws-certification/latest/ai-professional-01/ai-professional-01-domain5.html — AWS — date non affichée — consulté 2026-10-20 — confiance haute — O.

8. **AIP-C01, modalités** : 300 USD, 180 minutes, 75 questions, dans un centre Pearson VUE ou surveillé en ligne. Langues : anglais, japonais, coréen, chinois simplifié, **pas de français**. La page ne mentionne pas de bêta. La durée de validité n'est pas indiquée sur la page lue : non vérifié.
   — Source : https://aws.amazon.com/certification/certified-generative-ai-developer-professional/ — AWS — date non affichée — consulté 2026-10-20 — confiance haute — O.

### Databricks

9. **Databricks Certified Generative AI Engineer Associate**, guide en vigueur au 18 mars 2026. 45 questions, 90 minutes, 200 USD, surveillé en ligne, **valable 2 ans** (on recertifie en repassant l'examen complet). **Le guide 2026 ne donne pas de pondération par section.**
   - Section 6 « Evaluation and Monitoring » : « Evaluate agent performance using MLflow scoring and tracing » ; « **Identify evaluation judges that require ground truth** » ; « Use Databricks custom Scorers for evaluating agents and LLMs » ; « Incorporate SME feedback to improve agent performance » ; « Select an LLM choice … based on a set of quantitative evaluation metrics » ; inference tables, Agent Monitoring, AI Gateway.
   - Section 2 : « Use tools and metrics to evaluate retrieval performance ».
   - Section 3 : « Qualitatively assess responses… » et « Compare the evaluation and monitoring phases of the Gen AI application life cycle ».
   - La question d'exemple n° 10 porte sur la calibration des experts métier avec des grilles (rubrics) et sur `mlflow.genai.evaluate()`. Elle écarte l'usage d'un LLM juge comme vérité de référence.

   Langues : non indiquées dans le guide, non vérifié.
   — Source : « Databricks Certified Generative AI Engineer Associate – Exam Guide – Mar26 », https://www.databricks.com/sites/default/files/2026-03/Databricks-Certified-Generative-AI-Engineer-Associate-Exam-Guide-Mar26.pdf — Databricks — 2026-03-18 — consulté 2026-10-20 — confiance haute — O.

### Google Cloud

10. **Professional Machine Learning Engineer**, guide en vigueur au 1er juin 2026, rebaptisé « Gemini Enterprise Agent Platform » à la place de Vertex AI. Sections : 1 Low-code AI (~13 %), 2 Collaborating to manage data and models (~16 %), 3 Scaling prototypes (~21 %), 4 Serving (~20 %), 5 Pipelines (~18 %), 6 Monitoring AI solutions (~13 %). Items d'évaluation :
    - 2.3 « **Evaluating predictive and gen AI solutions (e.g., model evaluation metrics and LLM-as-a-judge)** » ;
    - 6.2 « Monitoring, testing, and evaluating gen AI solutions » et « continuous evaluation metrics for production models » ;
    - 1.2 « Evaluating and selecting the appropriate model … from Model Garden » ;
    - 4.1 tests A/B et canary.

    L'évaluation GenAI n'y occupe que quelques items.
    — Source : « Professional Machine Learning Engineer – Certification exam guide as of June 1, 2026 », https://services.google.com/fh/files/misc/professional_machine_learning_engineer_exam_guide_english_new.pdf — Google Cloud — 2026-06-01 — consulté 2026-10-20 — confiance haute — O.

11. **PMLE, modalités** : 200 USD, 2 heures, 50 à 60 questions, surveillé en ligne ou en centre. Langues : anglais et japonais, **pas de français**. La validité renvoie à la FAQ de renouvellement, non lue.
    — Source : https://cloud.google.com/learn/certification/machine-learning-engineer — Google Cloud — date non affichée — consulté 2026-10-20 — confiance haute — O.

12. **Generative AI Leader** : un guide d'étude officiel existe (https://services.google.com/fh/files/misc/generative_ai_leader_study_guide_english.pdf), mais **il n'a pas été lu**. La place de l'évaluation dans ses objectifs est donc non vérifiée. Il s'agit d'une certification orientée décideurs, d'après le titre.
    — Confiance basse — résultat de recherche seulement.

### NVIDIA

13. **NCP-GENL (NVIDIA-Certified Professional: Generative AI LLMs)** : domaine **Evaluation à 7 %** (« Assessing LLMs via quantitative and qualitative metrics », conception du cadre d'évaluation, benchmarking, analyse d'erreurs, évaluation à l'échelle), plus **Production Monitoring and Reliability à 7 %**. 200 USD, 120 minutes, 60 à 70 questions, surveillé à distance, anglais seulement, valable 2 ans. Statut ambigu : la page affiche « Coming soon » et un lien « Register for Exam ».
    — Source : https://www.nvidia.com/en-us/learn/certification/generative-ai-llm-professional/ — NVIDIA — date non affichée — consulté 2026-10-20 — confiance moyenne (lecture par un modèle de synthèse, statut ambigu) — O.

14. **NCA-GENL (Associate)** : la page officielle n'a pas été lue. Une ventilation non officielle donne Experimentation à 22 % et Trustworthy AI à 10 % — non vérifié — S.

### ISTQB / CFTL

15. **ISTQB CT-AI v2.0** : annonce publiée le 21 avril 2026 (mise à jour 15 mai 2026), disponibilité générale datée du 17 avril 2026 d'après d'autres sources.
    - Le syllabus est réorganisé autour du cycle de vie du ML (données, modèle, système) et passe de 11 à 7 chapitres (S).
    - Il comporte une « **dedicated coverage of testing generative AI and large language models** », avec test exploratoire et red teaming.
    - La formation recommandée passe de 4 à 3 jours.
    - L'annonce officielle **ne mentionne pas le LLM-as-a-judge**. Une source secondaire évoque l'usage d'un « second model as an automated oracle » : non vérifié.
    - Le v1.0 reste disponible en anglais jusqu'au 21/04/2027 et dans les autres langues jusqu'au 21/10/2027 (S).
    — Source : « ISTQB releases Certified Tester AI Testing (CT-AI) syllabus version 2.0 », https://istqb.org/istqb-releases-certified-tester-ai-testing-ct-ai-syllabus-version-2-0/ — ISTQB — 2026-04-21 / 2026-05-15 — consulté 2026-10-20 — confiance haute pour le contenu cité — O.

16. **Le CFTL publie le syllabus CT-AI v2.0 en français** (PDF de 106 pages, daté du 17/04/2026, mis en ligne en juin 2026 d'après l'URL). Le contenu détaillé n'a pas pu être lu (PDF illisible par l'outil).
    — Source : https://cftl.fr/wp-content/uploads/2026/06/ISTQB-_CT-AI_Syllabus_v2.0-FR.pdf — CFTL — 2026-04-17 — consulté 2026-10-20 — confiance haute pour l'existence de la version française, basse pour le contenu — O.

17. **CT-AI, format et prix en France** : selon Global Knowledge, qui décrit encore le v1.0, l'examen est un QCM de 40 questions en 90 minutes, réussi à 65 %, passé en français via GASQ. Le CTFL est un prérequis. La formation de 5 jours coûte 3 250 € HT. Le prix de l'examen seul n'a pas été trouvé.
    — Source : globalknowledge.com/fr-fr (formation ISTQB CT-AI) — consulté 2026-10-20 — confiance basse — S.

### IAPP

18. **AIGP** : la page officielle ne détaille ni les domaines, ni la langue, ni le prix, ni le test ou la validation des modèles. Elle renvoie au PDF « Body of Knowledge and Exam Blueprint », qui n'a pas été lu. La couverture de l'évaluation et la disponibilité en français sont non vérifiées.
    — Source : https://iapp.org/certify/aigp/ — IAPP — date non affichée — consulté 2026-10-20 — confiance basse — O.

### Certification indépendante « évaluation LLM »

19. **Aucune certification reconnue et indépendante, centrée sur l'évaluation de LLM et passée sous surveillance, n'a été trouvée.** Le seul cas proche est l'« AI Evaluator Certification » d'Annotation Academy : 249 USD, examen final surveillé via ClassMarker avec vérification d'identité. C'est une certification commerciale orientée annotation et notation, sans reconnaissance établie.
    — Source : https://annotation.academy/blog/what-is-ai-evaluator-certification et https://annotation.academy/pricing — consulté 2026-10-20 (via résultat de recherche) — confiance basse — S.

20. **Certifications Claude (Anthropic)** : des sources secondaires signalent des parcours surveillés lancés le 12 mars 2026 via le Claude Partner Network, réservés aux organisations partenaires. Non vérifié sur une page Anthropic.
    — Source : aiskillcerts.com, flashgenius.net — confiance basse — S.

## Tableau

| Certification | Organisme | Domaine évaluation et poids | Ce qui est évalué sur l'éval GenAI | Format | Prix | FR ? | Validité | Source |
|---|---|---|---|---|---|---|---|---|
| AI-103 Azure AI Apps and Agents Developer Associate | Microsoft | Pas de domaine dédié ; items répartis dans « Plan and manage » (25–30 %) et « GenAI and agentic » (30–35 %) | Évaluateurs Foundry, évaluations de sécurité, fabrications, pertinence, qualité ; évaluation d'agents et analyse d'erreurs ; monitoring du grounding ; tracing | Surveillé, 120 min, Pearson VUE | Selon le pays (France non affichée) | **Oui** | 1 an, renouvellement gratuit en ligne | learn.microsoft.com study guide AI-103 (maj 2026-10-15) |
| AI-300 Machine Learning Operations Engineer Associate | Microsoft | **GenAI QA and observability 10–15 %**, plus optimisation RAG et fine-tuning 10–15 % | Jeux de test et mapping, groundedness, relevance, coherence, fluency, évaluations de risque, workflows d'évaluation automatisés avec métriques personnalisées, RAG avec A/B, données synthétiques et suivi du fine-tuning, comparaison de variantes de prompts | Surveillé, 120 min | Selon le pays | **Non** (anglais) | 1 an, renouvellement gratuit | learn.microsoft.com study guide AI-300 (maj 2026-10-15) |
| AIP-C01 Generative AI Developer – Professional | AWS | **D5 Testing, Validation and Troubleshooting 11 %** (tâche 5.1 sur l'évaluation) | LLM-as-a-Judge, évaluation RAG, qualité de la recherche, Bedrock Model et Agent Evaluations, A/B et canary, régression, portes de qualité, annotation humaine, taux d'hallucination, évaluation d'agents | 75 questions, 180 min, centre ou en ligne | 300 USD | **Non** (EN, JA, KO, ZH) | Non vérifié | docs.aws.amazon.com exam guide AIP-C01 |
| Generative AI Engineer Associate | Databricks | Section 6 Evaluation and Monitoring, **poids non publié** (guide de mars 2026) | MLflow scoring et tracing, juges avec ou sans vérité de référence, custom Scorers, retours d'experts métier, `mlflow.genai.evaluate()`, métriques de recherche, monitoring | 45 questions, 90 min, en ligne | 200 USD | Non vérifié | 2 ans | Guide Databricks Mar26 (2026-03-18) |
| Professional ML Engineer | Google Cloud | Quelques items en 2.3 (~16 %) et 6.2 (~13 %) | « model evaluation metrics and LLM-as-a-judge » ; monitoring, test et évaluation GenAI ; évaluation continue | 50–60 questions, 2 h, en ligne ou centre | 200 USD | **Non** (EN, JA) | Renouvellement (FAQ non lue) | Guide PMLE du 2026-06-01 |
| Generative AI Leader | Google Cloud | Non vérifié | Non vérifié | Non vérifié | Non vérifié | Non vérifié | Non vérifié | Guide d'étude non lu |
| NCP-GENL Generative AI LLMs Professional | NVIDIA | **Evaluation 7 %** et Production Monitoring 7 % | Métriques quantitatives et qualitatives, cadre d'évaluation, benchmarking, analyse d'erreurs | 60–70 questions, 120 min, à distance | 200 USD | **Non** | 2 ans | nvidia.com (statut « Coming soon » ambigu) |
| CT-AI v2.0 | ISTQB / CFTL | Chapitre dédié au test de GenAI et LLM, poids non vérifié | Test exploratoire, red teaming, oracles, approches statistiques ; LLM juge non confirmé | QCM, 40 questions et 90 min en v1.0 (S) | Examen non trouvé ; formation 3 250 € HT (S) | **Oui** (syllabus FR du CFTL) | Non vérifié (ISTQB : à vie en général, non vérifié) | istqb.org (2026-04-21) ; cftl.fr |
| AIGP | IAPP | Non vérifié | Non vérifié (gouvernance) | Non vérifié | Non vérifié | Non vérifié | Non vérifié | iapp.org/certify/aigp |
| AI Evaluator Certification | Annotation Academy | Toute la certification | Annotation et notation de sorties d'IA | Examen surveillé ClassMarker avec vérification d'identité | 249 USD | Non vérifié | Non vérifié | annotation.academy (S) |

## Pistes

- **Pour un consultant dans l'écosystème Microsoft, AI-300 est l'examen le plus aligné sur l'évaluation GenAI** : jeux de test, métriques de qualité, évaluations de sécurité, évaluation RAG avec A/B, fine-tuning. Mais il n'est **qu'en anglais**. AI-103 est disponible en français, mais l'évaluation y est diluée.
- **AWS AIP-C01 a les objectifs officiels les plus explicites** : LLM-as-a-Judge, évaluation RAG, évaluation d'agents, portes de qualité. C'est le meilleur référentiel pour construire un programme de formation, même sans passer l'examen.
- **Databricks** a l'objectif le plus fin sur la méthode : juges avec ou sans vérité de référence, calibration des experts métier avec des grilles. C'est utile pour le contenu pédagogique de EvalDojo.
- Combinaison possible : AI-300 pour la validation dans l'écosystème interne, et les objectifs AWS 5.1 et Databricks section 6 comme grille de compétences pour EvalDojo.
- **ISTQB CT-AI v2.0 en français (CFTL)** : seul examen indépendant des éditeurs disponible en français, mais orienté test logiciel. Il faut lire le syllabus FR, au chapitre GenAI, pour savoir s'il couvre le LLM juge et les métriques.
- À vérifier ensuite :
  - page officielle des retraits Microsoft (date de retrait d'AI-102) ;
  - prix Microsoft en France (page de tarification par pays) ;
  - validité AWS (FAQ de recertification) ;
  - langues Databricks ;
  - statut réel de NCP-GENL ;
  - PDF du Body of Knowledge AIGP ;
  - guide d'étude Google Generative AI Leader.

## Cherché sans trouver

- Date officielle de retrait d'AI-102 sur une page Microsoft (seules des sources secondaires ont été trouvées).
- Prix d'AI-103 et d'AI-300 en France (non affiché sur les pages d'examen).
- Validité de la certification AWS AIP-C01 et statut bêta ou GA (aucune mention de bêta sur la page officielle).
- Pondération de la section Evaluation and Monitoring de Databricks (absente du guide 2026) et langues proposées.
- Contenu détaillé du syllabus CT-AI v2.0 (PDF du CFTL illisible par l'outil), mention d'un LLM juge, prix de l'examen en France via le CFTL.
- Domaines AIGP, langue française et objectifs de test et d'évaluation des modèles.
- Objectifs d'évaluation du Google Generative AI Leader.
- Page officielle NCA-GENL et pondérations.
- **Une certification indépendante, reconnue et surveillée, centrée sur l'évaluation de LLM ou d'IA** : rien trouvé en dehors d'un certificat commercial (Annotation Academy).
