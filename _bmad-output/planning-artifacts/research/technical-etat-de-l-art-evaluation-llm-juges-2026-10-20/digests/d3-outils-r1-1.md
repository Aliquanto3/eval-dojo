# d3 – Outils d'évaluation (RAG, récupération, fine-tuning) – recherche r1-1

Consulté le 2026-10-20. Budget : 19 appels d'outils. Les pages de releases GitHub n'affichent pas l'année et ne donnent pas la licence : les années sont déduites (indiquées « année non affichée »). Aucune licence n'a été vérifiée.

## Constats

- **RAGAS : dernière release v0.4.3 au 13 janvier ; rien de plus récent affiché.** Vitalité à vérifier : rythme mensuel jusqu'en janvier, puis plus de release sur la page. Année non affichée.
  - source : « Releases · explodinggradients/ragas », https://github.com/explodinggradients/ragas/releases ; éditeur : GitHub / Ragas ; date : 13 janv. (année non affichée) ; consulté 2026-10-20 ; confiance : moyenne ; classe : version.
- **RAGAS faithfulness = LLM en 3 étapes : décomposition en énoncés, vérification de chaque énoncé contre le contexte, ratio énoncés soutenus / total.** Variante `FaithfulnesswithHHEM` qui remplace l'étape de vérification par le classifieur Vectara HHEM-2.1-Open. La page ne mentionne aucune validation humaine et ne précise pas quelles étapes sont faites par le LLM.
  - source : « Faithfulness – Ragas docs », https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/faithfulness/ ; éditeur : Ragas ; date : non affichée ; consulté 2026-10-20 ; confiance : haute ; classe : métrique.
- **Article RAGAS (Es et al.) : cadre « reference-free » (qualité de récupération, fidélité, qualité de génération).** Première soumission le 26 sept. 2023, v2 du 28 avr. 2025. Le résumé arXiv ne mentionne ni WikiEval ni chiffre d'accord humain ; le texte complet n'a pas été lu : l'accord humain sur WikiEval reste non vérifié ici.
  - source : « Ragas: Automated Evaluation of RAG », https://arxiv.org/abs/2309.15217 ; éditeur : arXiv ; date : 2023-09-26 (v2 2025-04-28) ; consulté 2026-10-20 ; confiance : haute (dates et résumé) ; classe : validation-humaine.
- **Un résumé de recherche (secondaire) rapporte que, dans l'article RAGAS, les métriques s'alignent mieux avec les humains que deux baselines, la fidélité étant la plus forte et la pertinence du contexte la plus difficile.** Source secondaire, chiffres non lus.
  - source : résultats de recherche sur https://arxiv.org/pdf/2309.15217 ; éditeur : arXiv ; date : 2023 ; consulté 2026-10-20 ; confiance : basse ; classe : validation-humaine.
- **GroUSE (étude indépendante) : les cadres automatiques d'évaluation RAG « négligent des modes d'échec importants, même avec GPT-4 comme juge ».** La corrélation avec GPT-4 est un proxy incomplet de la qualité d'un juge ; il faut la compléter par des tests unitaires de modes d'échec. Le résumé ne nomme ni RAGAS ni DeepEval et ne compare pas à des humains (référence = GPT-4 et tests unitaires du benchmark). Un résumé de recherche attribue à l'étude une mauvaise performance de RAGAS et DeepEval sur de nombreux tests individuels : point non confirmé dans le résumé lu.
  - source : « GroUSE: A Benchmark to Evaluate Evaluators in Grounded QA », https://arxiv.org/abs/2409.06595 ; éditeur : arXiv / COLING 2025 ; date : 2024-09-10 (v3 2025-01-30) ; consulté 2026-10-20 ; confiance : haute (résumé), basse (attribution à RAGAS/DeepEval) ; classe : critique. Attention : critique visant des versions de 2024.
- **Étude télécom (indépendante) : la fidélité est globalement concordante avec l'évaluation manuelle ; AnsSim, AnsRel et ConRel sont jugées instables et peu fiables.** Lu seulement via un résumé de recherche, chiffres non vus.
  - source : « Evaluation of RAG Metrics for QA in the Telecom Domain », https://arxiv.org/pdf/2407.12873 ; éditeur : arXiv ; date : 2024 (juillet d'après l'identifiant) ; consulté 2026-10-20 ; confiance : basse ; classe : critique.
- **Étude sur graphes de connaissances : corrélation avec l'annotation humaine faible pour la pertinence du contexte, moyenne à haute pour les autres métriques.** Résumé de recherche seulement.
  - source : « Knowledge-Graph Based RAG System Evaluation Framework », https://arxiv.org/pdf/2510.02549 ; éditeur : arXiv ; date : 2025-10 (d'après l'identifiant) ; consulté 2026-10-20 ; confiance : basse ; classe : critique.
- **DeepEval : release « Latest » v4.2.4 (22 sept.) ; « Setup wizard 0.1.0 » le 16 oct.** Rythme de release soutenu. Années non affichées.
  - source : « Releases · confident-ai/deepeval », https://github.com/confident-ai/deepeval/releases ; éditeur : GitHub / Confident AI ; date : 22 sept. et 16 oct. ; consulté 2026-10-20 ; confiance : moyenne ; classe : version.
- **TruLens : v2.16.0 le 19 oct. (dernière).** Très actif (2.15.0 le 5 oct.). Non vérifié : composition de la « RAG triad » et validation humaine (pas de page de métriques lue).
  - source : « Releases · truera/trulens », https://github.com/truera/trulens/releases ; éditeur : GitHub / TruEra-Snowflake ; date : 19 oct. ; consulté 2026-10-20 ; confiance : moyenne ; classe : version.
- **Arize Phoenix : arize-phoenix v20.23.0 le 16 oct. ; arize-phoenix-evals v3.9.2 le 9 oct.** Très actif.
  - source : « Releases · Arize-ai/phoenix », https://github.com/Arize-ai/phoenix/releases ; éditeur : GitHub / Arize ; date : 16 oct. ; consulté 2026-10-20 ; confiance : moyenne ; classe : version.
- **Promptfoo : 0.124.1 le 8 oct.** Actif.
  - source : « Releases · promptfoo/promptfoo », https://github.com/promptfoo/promptfoo/releases ; éditeur : GitHub / Promptfoo ; date : 8 oct. ; consulté 2026-10-20 ; confiance : moyenne ; classe : version.
- **Inspect AI : v0.3.282 le 19 oct. ; Opik : 2.2.105 le 19 oct. ; MLflow : 3.17.1 le 13 oct. (changelog de 2.11.5 daté 2026-09-23).** Tous très actifs.
  - source : https://github.com/UKGovernmentBEIS/inspect_ai/releases , https://github.com/comet-ml/opik/releases , https://github.com/mlflow/mlflow/releases ; éditeurs : UK AISI, Comet, MLflow/Databricks ; dates : oct. ; consulté 2026-10-20 ; confiance : moyenne ; classe : version.
- **lm-evaluation-harness : v0.4.13 le 31 août (Latest), puis v0.4.12 le 11 mai, v0.4.11 le 13 fév.** Années non affichées, probablement 2026 ; quelques releases par an.
  - source : « Releases · EleutherAI/lm-evaluation-harness », https://github.com/EleutherAI/lm-evaluation-harness/releases ; éditeur : GitHub / EleutherAI ; date : 31 août ; consulté 2026-10-20 ; confiance : moyenne ; classe : version.
- **lighteval : v0.13.0 le 24 nov. ; la page cite 2025 pour la v0.12.0 (4 nov.).** La v0.13.0 date donc probablement de 2025 : aucune release 2026 visible, vitalité apparemment faible. Page tronquée (non lue en entier).
  - source : « Releases · huggingface/lighteval », https://github.com/huggingface/lighteval/releases ; éditeur : GitHub / Hugging Face ; date : 24 nov. (2025 probable) ; consulté 2026-10-20 ; confiance : basse ; classe : version.
- **Microsoft Foundry (Azure AI Evaluation) : évaluateurs RAG = Retrieval (juge LLM, pertinence des chunks, sans vérité terrain), Groundedness (juge LLM, déploiement GPT au choix), Groundedness Pro (préversion, service Azure AI Content Safety, booléen), Relevance (juge LLM), Response Completeness (préversion, vs vérité terrain), Document Retrieval (NDCG, XDCG, Fidelity, Max Relevance, Holes contre des jugements de pertinence humains, qrels).** Échelle 1 à 5, seuil de réussite par défaut 3, sortie avec « reason ». La page ne publie aucune corrélation avec des humains.
  - source : « RAG Evaluators for Generative AI – Microsoft Foundry », https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/rag-evaluators ; éditeur : Microsoft ; date : ms.date 2026-06-02, mise à jour 2026-08-26 ; consulté 2026-10-20 ; confiance : haute ; classe : métrique.
- **Distinction pédagogique : Foundry sépare des métriques de récupération classiques calculées sur labels humains (NDCG) et une métrique par juge LLM sans labels (Retrieval).** Les premières supposent un coût d'annotation, la seconde non.
  - source : même page Foundry ; éditeur : Microsoft ; date : 2026-08-26 ; consulté 2026-10-20 ; confiance : haute ; classe : métrique.
- **LangSmith « Align Evals » : workflow en 4 étapes (choisir des runs, les envoyer en file d'annotation pour étiquetage humain, tester le prompt du juge contre les labels, itérer) ; « alignment score », comparaison humain/LLM côte à côte, baseline enregistrée.** Annoncé le 29 juillet 2025. Les docs décrivent aussi des corrections humaines réinjectées en few-shot. Lu via résumé de recherche (pages non ouvertes), état actuel de l'UI non vérifié.
  - source : « Introducing Align Evals », https://blog.langchain.com/introducing-align-evals ; docs https://docs.langchain.com/langsmith/improve-judge-evaluator-feedback ; éditeur : LangChain ; date : 2025-07-29 ; consulté 2026-10-20 ; confiance : moyenne ; classe : validation-humaine.
- **Thomas et al. (SIGIR 2024) : un LLM avec un prompt choisi grâce aux retours de vrais chercheurs produit des labels de pertinence aussi précis que des annotateurs humains, et aussi utiles pour classer les systèmes et repérer les requêtes difficiles.** Réserves des auteurs : sensibilité aux reformulations du prompt, besoin de labels humains « gold ». Chiffres d'accord non lus.
  - source : « Large Language Models Can Accurately Predict Searcher Preferences », https://arxiv.org/abs/2309.10621 ; éditeur : Microsoft Research / SIGIR 2024 ; date : v1 2023-09 (publié 2024) ; consulté 2026-10-20 ; confiance : moyenne (via résumé) ; classe : validation-humaine.
- **Clarke & Dietz : les jugements par LLM (UMBRELA, TREC 2024) ne peuvent pas remplacer les humains.** Arguments : un système conçu pour exploiter la métrique obtient des scores gonflés ; si tous les systèmes utilisent UMBRELA en re-ranking final, les classements sont faussés (circularité) ; « narcissisme » des LLM ; les désaccords se concentrent sur les meilleurs systèmes. Résumé de recherche d'après arXiv (v1 déc. 2024, révisé juin 2025).
  - source : « LLM-based relevance assessment still can't replace human relevance assessment », https://arxiv.org/abs/2412.17156 ; éditeur : arXiv ; date : 2024-12 (révisé 2025-06) ; consulté 2026-10-20 ; confiance : moyenne ; classe : critique.

## Tableau

| Outil | Dernière version / date | Métriques phares | Mode de calcul | Validation humaine publiée ? | Licence |
|---|---|---|---|---|---|
| RAGAS | v0.4.3, 13 janv. (année non affichée) | faithfulness, answer relevancy, context precision/recall | Juge LLM (décomposition en énoncés, vérification) ; variante HHEM | Article 2023 (WikiEval) : chiffres non vérifiés ; docs : aucune | non vérifiée |
| DeepEval | v4.2.4, 22 sept. ; wizard 0.1.0, 16 oct. | non lues | non vérifié | non vérifié | non vérifiée |
| TruLens | 2.16.0, 19 oct. | RAG triad (non vérifié) | non vérifié | non vérifié | non vérifiée |
| Arize Phoenix | 20.23.0, 16 oct. (evals 3.9.2) | non lues | non vérifié | non vérifié | non vérifiée |
| LangSmith | SaaS, pas de release lue | évaluateurs personnalisés, Align Evals | Juge LLM calibré sur labels | Outil d'alignement fourni (pas une étude publiée) | non vérifiée |
| Promptfoo | 0.124.1, 8 oct. | non lues | non vérifié | non vérifié | non vérifiée |
| Azure / Foundry evaluators | doc mise à jour 2026-08-26 | Groundedness, Relevance, Retrieval, Completeness, NDCG/XDCG | Juge LLM (1 à 5, seuil 3) ; NDCG sur labels humains ; Groundedness Pro via Content Safety | Aucune sur la page | non vérifiée |
| MLflow | 3.17.1, 13 oct. | non lues | non vérifié | non vérifié | non vérifiée |
| Inspect AI | 0.3.282, 19 oct. | non lues | non vérifié | non vérifié | non vérifiée |
| Opik | 2.2.105, 19 oct. | non lues | non vérifié | non vérifié | non vérifiée |
| lm-evaluation-harness | v0.4.13, 31 août | benchmarks (non détaillé) | non vérifié | non vérifié | non vérifiée |
| lighteval | v0.13.0, 24 nov. (2025 probable) | non lues | non vérifié | non vérifié | non vérifiée |

## Pistes

- Lire le texte complet de l'article RAGAS (accord WikiEval chiffré) et GroUSE : confirmer si RAGAS/DeepEval y sont évalués.
- Études indépendantes à lire en détail pour les chiffres : GroUSE, 2407.12873, 2510.02549.
- Lire les docs Phoenix evals, Promptfoo (model-graded), TruLens (feedback functions), DeepEval (G-Eval) : prompt du juge et éventuel outil d'alignement.
- Lire UMBRELA (Upadhyay et al.) et le texte complet de Thomas et al. pour les chiffres d'accord.
- Fine-tuning : docs lm-evaluation-harness (QCM, log-vraisemblance), contamination, OpenAI Evals, Azure fine-tuning evaluation.
- Pédagogie : une même appellation (« faithfulness », « groundedness ») recouvre des calculs différents (énoncés + ratio chez RAGAS, échelle 1-5 chez Foundry, booléen strict chez Groundedness Pro).

## Cherché sans trouver

- Licences de tous les outils (non affichées sur les pages de releases).
- Chiffres d'accord humain de l'article RAGAS sur WikiEval.
- Validation humaine publiée pour DeepEval, TruLens, Phoenix, Promptfoo, MLflow, Opik, Inspect AI, Foundry (non cherchée en profondeur).
- Phoenix et Promptfoo : fonction d'alignement du juge avec labels humains (non vérifiée ; seul LangSmith confirmé).
- Évaluation du fine-tuning (OpenAI Evals, Azure fine-tuning evaluation), contamination, jeu de test tenu à part, comparaison par paires : non couverts faute de budget.
- Années exactes des dates des pages de releases (non affichées).
