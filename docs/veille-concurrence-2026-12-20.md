<!-- Veille concurrentielle du 2026-12-20, faite depuis la recherche par topic GitHub et le web. Synthèse des dix projets : https://claude.ai/artifact/V3WtjaFGqRpjUdtVXCkREA -->

# eval-dojo

**Objectif initial** : former au **jugement** en évaluation d'IA générative (décider, justifier, diagnostiquer), pas seulement aux bonnes pratiques. Six modules : mesurer la mesure, juges, RAG, données, fine-tuning, agents. Public : Anaël d'abord (positionnement du 2026-10-20 : niveau d'environ 2 sur 4), puis d'autres apprenants, en autonomie ou en atelier ; application locale, clés personnelles ou mode précalculé sans clé.
**Topics étudiés** : llm-evaluation, llm-as-a-judge, rag, fine-tuning (bmad ignoré : c'est la méthode de développement).

## Concurrents principaux

Étoiles et dates relevées le 2026-12-20 sur GitHub. Les cours forment, les outils sont ceux que l'apprenant devra savoir choisir.

| Concurrent (lien) | Type / maturité | Features | Fond technique | Interface |
|---|---|---|---|---|
| [AI Evals for Engineers & PMs](https://maven.com/parlance-labs/evals) (Husain et Shankar) | Cours payant en cohorte, 4 semaines à 3-5 h par semaine, toujours programmé | Analyse d'erreurs, conception d'évaluateurs, tests continus ; projet fil rouge : un agent instrumenté | Méthode de référence : lecture de traces, open puis axial coding, juge validé par TPR et TNR séparés | Séances en direct enregistrées, support écrit de plus de 200 pages, accès à vie ; sans certificat selon une fiche tierce |
| [Evaluating AI Agents](https://www.deeplearning.ai/short-courses/evaluating-ai-agents) (DeepLearning.AI avec Arize) | Cours court gratuit, débutant, 2 h 16 | Choisir pour chaque composant d'un agent entre évaluateur par code, LLM juge ou humain | Adossé à Phoenix (Arize) ; « Automated Testing for LLMOps » (1 h 12) complète sur l'éval en CI | Vidéos + notebooks hébergés, aucune installation |
| [Kiln](https://github.com/Kiln-AI/Kiln) | App de bureau gratuite + bibliothèque MIT, 5,4 k★, actif (2026-12-19) | **Couvre les cinq thèmes d'EvalDojo** : générateur d'évals (juge + jeu synthétique), golden set noté par un humain, comparaison de juges, RAG avec évals générées, données synthétiques, fine-tuning sans code | Alignement juge/humain par Kendall τ (défaut), Spearman, Pearson, MAE, MSE ; rien sur l'accord corrigé du hasard ni TPR/TNR | Installation en un clic (Mac, Windows, Linux), local avec ses clés ou Ollama, synchro Git ; pensé pour les non-codeurs |
| Plateformes de traces et d'annotation : [LangSmith](https://docs.langchain.com/langsmith/improve-judge-evaluator-feedback), [Langfuse](https://github.com/langfuse/langfuse) 38,8 k★, [Opik](https://github.com/comet-ml/opik) 23,7 k★, [Phoenix](https://github.com/Arize-ai/phoenix) 12,7 k★ | Produits actifs ; Arize en cours de rachat selon la recherche du projet | Files d'annotation, juges en ligne et hors ligne, expériences, suivi en production | LangSmith « Align Evaluator » : score d'alignement = **pourcentage d'accord brut** avec l'humain, environ 20 exemples équilibrés conseillés | Interfaces web riches ; ce sont des outils, pas des cours |
| [DeepEval](https://github.com/confident-ai/deepeval) | Framework, 20,4 k★, actif | Métriques prêtes à l'emploi (G-Eval, hallucination, RAG, agents), tests à la manière de pytest | Juges sur n'importe quel LLM ; la plateforme Confident AI regroupe les traces en échec en modes de défaillance | Bibliothèque Python + plateforme web payante |
| [Ragas](https://github.com/vibrantlabsai/ragas) | Bibliothèque, 16,6 k★, déplacée chez vibrantlabsai, dernier push 2026-11-14 | Métriques RAG de référence (fidélité, pertinence du contexte et de la réponse), génération de jeux de test | Métriques surtout par LLM juge, rarement validées contre l'humain par l'utilisateur | Bibliothèque Python seule |
| [promptfoo](https://github.com/promptfoo/promptfoo) | CLI, 28,7 k★, actif ; **rachat annoncé par OpenAI le 2026-03-09** | Comparaison côte à côte de prompts et de modèles, assertions, red teaming | Configuration déclarative (YAML), éval en CI | CLI + visionneuse web locale en matrice |
| [Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai) (AISI britannique) 3,6 k★ et [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) (EleutherAI) 14,7 k★ | Frameworks d'évaluation de modèles, actifs | Benchmarks standard (lm-eval) ; tâches, solveurs, notation par modèle, agents en sandbox (Inspect) | Les références pour évaluer un modèle fine-tuné et publier un score comparable | Inspect : visionneuse web des journaux, docs prêtes pour les agents de code ; lm-eval : CLI |

**Abandonnés ou figés** : [openai/evals](https://github.com/openai/evals) (dernier push 2026-04-14, fermé selon la recherche du projet) ; [evaluation-guidebook](https://github.com/huggingface/evaluation-guidebook) de Hugging Face (dernier push 2025-12-03, marqué « no longer maintained »).

## Ce qui distingue déjà le projet

- **Il forme au jugement, pas à l'outil** : réponse libre avant les options, confiance de 1 à 3, diagnostic de cas, simulation d'entretien. Les cours gratuits s'arrêtent au quiz, les outils calculent à la place de l'apprenant.
- **Il enseigne à mesurer la mesure** : accord corrigé du hasard, plafond humain, TPR/TNR. LangSmith affiche un accord brut, Kiln des corrélations : aucun n'apprend à douter du chiffre.
- **Il part de décisions réelles** : pilote de `slm-quality-bench`, verdicts de six juges, futur jeu français annoté par plusieurs personnes.
- **La fiche d'instrument par juge** (version, date, calibration ou « non mesuré ») et la règle « aucune tendance ne traverse un changement de juge » : aucun concurrent ne l'impose.
- **Le français** : la recherche du projet n'a trouvé aucune formation francophone dédiée à l'évaluation de LLM.
- **Agnostique du fournisseur, mode précalculé sans clé** : utile quand promptfoo, Arize et OpenAI Evals changent de main ou ferment.

## Pistes d'inspiration

Les cinq pistes de cette veille sont fusionnées dans `docs/pistes-veille.md` (vague du 2026-12-20), avec leurs sources, pour ne pas les tenir à deux endroits.

## Sources

- https://maven.com/parlance-labs/evals
- https://www.deeplearning.ai/short-courses/evaluating-ai-agents et https://www.deeplearning.ai/short-courses/automated-testing-llmops
- https://github.com/Kiln-AI/Kiln et https://docs.kiln.app/docs/evaluations
- https://docs.langchain.com/langsmith/improve-judge-evaluator-feedback
- https://github.com/langfuse/langfuse, https://github.com/comet-ml/opik, https://github.com/Arize-ai/phoenix
- https://github.com/confident-ai/deepeval
- https://github.com/vibrantlabsai/ragas
- https://github.com/promptfoo/promptfoo et https://openai.com/index/openai-to-acquire-promptfoo/
- https://github.com/UKGovernmentBEIS/inspect_ai et https://github.com/EleutherAI/lm-evaluation-harness
- https://github.com/openai/evals et https://github.com/huggingface/evaluation-guidebook
- Recherche du projet : `_bmad-output/planning-artifacts/research/technical-etat-de-l-art-evaluation-llm-juges-2026-10-20/sections/d4.md` (pédagogie des formations existantes)
- `gh search repos --topic` (llm-evaluation, llm-as-a-judge, rag, fine-tuning) et `gh api repos/…`, le 2026-12-20
