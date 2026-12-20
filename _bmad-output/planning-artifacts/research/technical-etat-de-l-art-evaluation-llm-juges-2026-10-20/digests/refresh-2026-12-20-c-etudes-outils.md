# Digest refresh-2026-12-20-c-etudes-outils — fraîcheur des études (alt-test, Thakur, HaluBench, Clarke & Dietz) et des outils d'évaluation

Consulté le 2026-12-20.

## Verdicts

| Point | Constat d'octobre | État au 2026-12-20 | Verdict | Sources |
|---|---|---|---|---|
| 1. Alt-test | arXiv v4 2025-08, seuils ω ≥ 0,5 et ε | Toujours v4 (8 août 2025). L'ACL Anthology liste l'article à ACL 2025 (long, 782). Aucune critique ni extension trouvée | Confirmé (nuance : article publié à ACL 2025) | [170] [171] |
| 2. Thakur et al. | π de Scott, juges sous le plafond humain | v6 du 2025-08-18, GEM2 2025. Message inchangé : les meilleurs juges restent sous l'accord humain-humain | Confirmé (nuance : versions v5-v6, 13 juges, écarts « jusqu'à 5 points ») | [172] |
| 3. HaluBench / RAGAS 66,9 % | RAGAS faithfulness 66,9 % | Aucune évaluation plus récente et vérifiée de RAGAS, DeepEval, TruLens ou Foundry face à des humains. GroUSE (2024) compare RAGAS et DeepEval | Rien de neuf (non réfuté) | [176] [177] |
| 4. Clarke & Dietz | τ 0,51, circularité | v3 du 2026-01-19. Overview TREC RAG 2025 : accord automatique/humain « limité » (κ ≤ 0,21 par jugement), τ « élevés » au niveau des runs. Reprise indépendante de la circularité (2504.19076) | Nuancé (renforcé sur le plan des jugements, mais classement des runs plus corrélé) | [173] [174] [175] |
| 5. Vitalité des outils | Voir ci-dessous | Tous actifs en décembre 2026, sauf RAGAS (dernière release le 14 nov.). Deux changements de propriétaire : Promptfoo (OpenAI), Arize/Phoenix (Dynatrace) | Renversé pour le statut Promptfoo et Phoenix ; confirmé pour les autres | [178]-[187] |
| 6. Alignement juge/humain | Question ouverte | MLflow : `judge.align()` documenté (MemAlign par défaut). LangSmith : Align Evals + few-shot. Phoenix : méthode documentée par Arize, outil AX. Promptfoo, DeepEval : pas de fonction native trouvée côté open source | Renversé (la question est tranchée pour MLflow et LangSmith) | [184] [188] [189] |

## Constats

1. **Alt-test sans nouvelle version.** Source : « The Alternative Annotator Test for LLM-as-a-Judge », Calderon, Reichart, Dror ; arXiv:2501.10970, https://arxiv.org/abs/2501.10970 ; versions v1 2025-01-19, v4 2025-08-08 (courante) ; consulté 2026-12-20 ; confiance haute ; primaire. La page arXiv ne mentionne aucune revue ni conférence.
2. **Alt-test publié à ACL 2025.** Source : ACL Anthology 2025.acl-long.782, https://aclanthology.org/2025.acl-long.782 ; ACL 2025 ; consulté 2026-12-20 via résultat de recherche (page non ouverte) ; confiance moyenne ; primaire. Une recherche de critiques ou d'extensions de 2026 ne renvoie rien (confiance basse sur l'absence : recherche web seule).
3. **Thakur et al. : v6 et publication GEM2 2025.** Source : « Judging the Judges », arXiv:2406.12624, https://arxiv.org/abs/2406.12624 ; v6 2025-08-18 ; consulté 2026-12-20 ; confiance haute ; primaire. 13 juges, 9 modèles examinés, écarts jusqu'à 5 points ; les meilleurs juges restent sous l'accord humain-humain. Le chiffre « ~8 points » d'octobre n'a pas été revérifié.
4. **Pas de réévaluation vérifiée des métriques RAG.** Un résumé de recherche attribuait à arXiv:2610.29722 (Levy, Shlomov, Choshen, « Retrieval Augmented Generation Compositionality », 2026-10-21, https://arxiv.org/abs/2610.29722) une validation de RAGAS sur 50 exemples (r = 0,83 face à un annotateur). La page de résumé ne mentionne ni RAGAS ni annotateurs : l'affirmation n'est **pas vérifiée**. Confiance basse ; primaire. GroUSE (https://arxiv.org/pdf/2409.06595, 2024) reste la comparaison RAGAS/DeepEval la plus proche ; consulté 2026-12-20 par résultat de recherche ; confiance moyenne ; primaire. Aucun test de TruLens ni des évaluateurs Foundry « Groundedness » face à des humains trouvé.
5. **Clarke & Dietz : v3 du 2026-01-19.** Source : arXiv:2412.17156, https://arxiv.org/abs/2412.17156 ; v1 2024-12-22, v2 2025-06-06, v3 2026-01-19 ; consulté 2026-12-20 ; confiance haute ; primaire. La page n'indique pas ce qui a changé en v3 ni de lieu de publication. Les chiffres d'octobre (τ 0,51, 5e contre 28e) viennent de la v2 et n'ont pas été recontrôlés sur la v3.
6. **TREC 2025 RAG : accord limité jugement par jugement.** Source : « Overview of the TREC 2025 RAG Track », Upadhyay, Thakur, Pradeep, Craswell, Campos, Lin ; arXiv:2603.09891, https://arxiv.org/abs/2603.09891 (HTML consulté) ; 2026-03-10 ; consulté 2026-12-20 ; confiance haute ; primaire. Cohen κ au plus 0,21 (22 narratifs), « limited agreement » ; τ de Kendall des runs décrits comme « élevés » (valeurs dans les figures, non lues). Le texte ne cite ni Clarke & Dietz ni la circularité. Le risque de circularité est reproduit de façon indépendante sur TREC RAG 2024 par arXiv:2504.19076 (https://arxiv.org/pdf/2504.19076) ; consulté par résultat de recherche ; confiance moyenne ; secondaire quant à la lecture.
7. **RAGAS : dépôt déplacé, toujours actif.** Source : API GitHub, https://github.com/vibrantlabsai/ragas (ex explodinggradients/ragas) ; v0.4.4 publiée 2026-11-14 ; Apache-2.0 ; non archivé ; consulté 2026-12-20 ; confiance haute ; primaire. Changement d'organisation GitHub (vibrantlabsai). Un blog affirmait « aucun commit depuis 2026-02-24 » : contredit par la release de novembre.
8. **DeepEval actif.** Source : https://github.com/confident-ai/deepeval, releases ; python-v4.2.4 le 2026-09-22 (la liste en haut montre aussi un tag « setup » du 2026-10-16) ; consulté 2026-12-20 ; confiance moyenne (pas de release Python datée après septembre dans les trois entrées lues) ; primaire. Licence Apache-2.0 selon un blog, non vérifiée sur le dépôt.
9. **TruLens très actif.** Source : https://github.com/truera/trulens, releases ; 2.17.2 le 2026-12-14 ; consulté 2026-12-20 ; confiance haute ; primaire. Appartient à Snowflake depuis 2024 (blog, secondaire).
10. **Phoenix actif, licence source-available, rachat d'Arize par Dynatrace.** Sources : https://github.com/Arize-ai/phoenix, release 23.2.0 le 2026-12-19, licence « Other » (Elastic License 2.0), non archivé ; consulté 2026-12-20 ; confiance haute ; primaire. Moor Insights, « Dynatrace Buys Arize… $915 Million », https://moorinsightsstrategy.com/field-notes/dynatrace-arize-acquisition/ , 2026-08-14 ; accord annoncé, clôture non confirmée ; confiance moyenne ; secondaire. L'article ne dit rien du sort de la licence de Phoenix.
11. **Promptfoo racheté par OpenAI.** Source : « OpenAI to acquire Promptfoo », https://openai.com/blog/openai-to-acquire-promptfoo , 2026-03-09 ; consulté 2026-12-20 via résultat de recherche ; confiance moyenne ; primaire (éditeur). OpenAI dit vouloir poursuivre l'open source. Dépôt GitHub : MIT, non archivé, release 0.128.0 le 2026-12-13 (https://github.com/promptfoo/promptfoo) ; confiance haute ; primaire. Aucun changement de licence constaté.
12. **Inspect AI actif.** Source : https://github.com/UKGovernmentBEIS/inspect_ai ; 0.3.298 le 2026-12-16 ; consulté 2026-12-20 ; confiance haute ; primaire.
13. **MLflow : alignement natif des juges.** Source : « Judge Alignment », https://mlflow.org/docs/latest/genai/eval-monitor/scorers/llm-judge/alignment/ ; consulté 2026-12-20 ; confiance haute ; primaire. `judge.align(traces, optimizer)` ; optimiseur par défaut MemAlign (SIMBA et GEPA disponibles) ; au moins 10 traces, 30 % de positifs et de négatifs recommandés ; retour humain nommé comme le juge. Dernière version PyPI : 3.18.2 (https://pypi.org/pypi/mlflow/json ; date non lue ; Apache-2.0 ; confiance moyenne). Les docs Databricks (version 3.14+) et d'anciennes pages (SIMBA par défaut) divergent : indiquer l'optimiseur explicitement.
14. **Phoenix/Arize : méthode d'alignement, outillage AX.** Source : « How to measure human-LLM judge alignment », Arize, https://arize.com/blog/measuring-human-llm-judge-alignment/ , juillet 2026 ; consulté 2026-12-20 ; confiance moyenne ; primaire (éditeur). Méthodologie manuelle (accord humain-humain, puis juge-humain, précision/rappel/F1) ; la partie outillée cite Arize AX, pas Phoenix. Une fonction d'alignement native dans Phoenix open source n'est pas établie.
15. **LangSmith : Align Evals et few-shot.** Source : https://docs.langchain.com/langsmith/create-few-shot-evaluators ; consulté 2026-12-20 via résultat de recherche ; confiance moyenne ; primaire. Score d'alignement = % d'accord juge/humain ; les corrections deviennent des exemples few-shot (5 par défaut) ; limites : évaluateurs au niveau du run seulement.
16. **Promptfoo et DeepEval.** Promptfoo : son guide « LLM as a judge » conseille de calibrer le juge sur des exemples étiquetés, sans fonction native d'alignement trouvée. DeepEval : l'alignement (matrice de confusion, annotations) existe dans la plateforme commerciale Confident AI, pas comme API open source documentée. Sources dans « Restes » ; confiance basse à moyenne ; secondaire (résumés de recherche).

## Sources

[170] Calderon, Reichart, Dror. The Alternative Annotator Test for LLM-as-a-Judge. https://arxiv.org/abs/2501.10970 (v4, 2025-08-08)
[171] ACL Anthology, 2025.acl-long.782. https://aclanthology.org/2025.acl-long.782
[172] Thakur et al. Judging the Judges. https://arxiv.org/abs/2406.12624 (v6, 2025-08-18)
[173] Clarke, Dietz. LLM-based relevance assessment still can't replace human relevance assessment. https://arxiv.org/abs/2412.17156 (v3, 2026-01-19)
[174] Upadhyay et al. Overview of the TREC 2025 RAG Track. https://arxiv.org/abs/2603.09891 (2026-03-10)
[175] LLM-Evaluation Tropes (reproduction de la circularité). https://arxiv.org/pdf/2504.19076 (résultat de recherche)
[176] Levy, Shlomov, Choshen. RAG Compositionality. https://arxiv.org/abs/2610.29722 (2026-10-21)
[177] GroUSE. https://arxiv.org/pdf/2409.06595 (résultat de recherche)
[178] RAGAS, API GitHub. https://github.com/vibrantlabsai/ragas
[179] DeepEval, releases. https://github.com/confident-ai/deepeval
[180] TruLens, releases. https://github.com/truera/trulens
[181] Arize Phoenix, dépôt et releases. https://github.com/Arize-ai/phoenix
[182] Promptfoo, dépôt et releases. https://github.com/promptfoo/promptfoo
[183] Inspect AI, releases. https://github.com/UKGovernmentBEIS/inspect_ai
[184] MLflow, Judge Alignment. https://mlflow.org/docs/latest/genai/eval-monitor/scorers/llm-judge/alignment/
[185] MLflow sur PyPI. https://pypi.org/pypi/mlflow/json
[186] Moor Insights, Dynatrace–Arize. https://moorinsightsstrategy.com/field-notes/dynatrace-arize-acquisition/
[187] OpenAI, rachat de Promptfoo. https://openai.com/blog/openai-to-acquire-promptfoo
[188] Arize, mesurer l'alignement juge-humain. https://arize.com/blog/measuring-human-llm-judge-alignment/
[189] LangSmith, évaluateurs few-shot. https://docs.langchain.com/langsmith/create-few-shot-evaluators

## Restes non vérifiés

- Contenu de la v3 de Clarke & Dietz : changements et chiffres non relus.
- Valeurs exactes de τ du TREC RAG 2025 (dans les figures).
- Réponses publiées de Thomas, Faggioli ou Upadhyay à Clarke & Dietz : non trouvées, non exclues.
- Alt-test : page ACL non ouverte ; absence de critiques établie seulement par recherche web.
- Validation de RAGAS dans arXiv:2610.29722 : non confirmée (le résumé n'en parle pas).
- Évaluateurs Azure Foundry « Groundedness » et TruLens face à des humains : rien trouvé.
- Clôture du rachat Dynatrace–Arize ; avenir de la licence de Phoenix ; clôture et licence futures de Promptfoo sous OpenAI.
- Date de la dernière release MLflow ; dernière release Python de DeepEval après septembre ; licence DeepEval sur le dépôt.
- Alignement : Phoenix open source, Promptfoo, DeepEval non vérifiés dans leur documentation officielle. Pages repérées mais non lues : https://www.promptfoo.dev/docs/guides/llm-as-a-judge/ et https://www.confident-ai.com/docs/llm-evaluation/core-concepts/llm-as-a-judge .
