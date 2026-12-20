# D4 – Pédagogie et offres de formation à l'évaluation de LLM (r1-1)

Recherche web du 2026-10-20. Les pages sont lues via un outil de résumé (WebFetch/WebSearch) : les chiffres sont à revérifier sur la page source avant de les citer.

## Constats

1. Le cours « AI Evals for Engineers & PMs » (Husain & Shankar) coûte 4 200 USD, dure 8 semaines à 3-5 h par semaine, avec 33 sessions live en 11 leçons, toutes enregistrées. Il comprend 6 devoirs optionnels corrigés (solutions et vidéos), un reader de plus de 200 pages, plus de 10 h d'office hours, un Discord et un certificat de complétion. Prochaine cohorte : 10 oct. au 21 nov. 2026, la dernière de 2026.
   - source : « AI Evals for Engineers & PMs », https://maven.com/parlance-labs/evals
   - éditeur : Maven (Parlance Labs, Husain & Shankar) | date de publication : non indiquée (page vivante, cohorte 2026) | consulté 2026-10-20 | confiance : moyenne (résumé par outil, une source) | classe : offre
2. Le même cours enseigne une méthode répétable de lecture de traces (remplacer le contrôle ponctuel à la main), puis le regroupement et la priorisation des modes de défaillance. La page ne cite pas « open coding » ni « axial coding » ; elle ne dit rien de l'annotation par l'apprenant ni du calcul d'accord.
   - source : même page
   - éditeur : Maven | date : non indiquée | consulté 2026-10-20 | confiance : moyenne | classe : approche
3. Note du cours : 4,7/5 sur 1 039 avis (page Maven) ; un agrégateur affilié donne 4,7 sur 768 avis. Le prix annoncé par des tiers varie (5 000 USD barré, 1 995 USD), sans doute selon la date. Un comparateur dit que le cours ne vaut le coût que si l'on suit les sessions live et livre le capstone.
   - source : « Best AI Product Management Courses (2026) — Reviewed », https://www.productcompass.pm/p/best-ai-product-management-courses (et page Maven ci-dessus)
   - éditeur : Product Compass (liens d'affiliation) | date : 2026 (jour exact non lu) | consulté 2026-10-20 | confiance : basse (source commerciale) | classe : avis
4. La méthode d'analyse d'erreurs de Husain, telle que rapportée par la FAQ de son blog et un guide Langfuse : lire soi-même environ 100 traces représentatives ; noter par trace un pass/fail et une phrase sur la première erreur (cause racine probable) ; regrouper ensuite en catégories ; calculer les taux pour prioriser. L'open coding est à faire à la main d'abord ; les regroupements proposés par un LLM doivent être relus par un humain (ils regroupent par ressemblance de surface).
   - source : « Error analysis to evaluate LLM applications », https://langfuse.com/blog/2025-08-29-error-analysis-to-evaluate-llm-applications ; « Q: What parts of evals can be automated with LLMs? », https://hamel.dev/blog/posts/evals-faq/what-parts-of-evals-can-be-automated-with-llms.html (ces deux pages n'ont été vues que dans les extraits de recherche, pas ouvertes)
   - éditeur : Langfuse ; hamel.dev | date : 2025-08-29 pour Langfuse ; FAQ non datée | consulté 2026-10-20 | confiance : moyenne | classe : approche
5. DeepLearning.AI « Evaluating AI Agents » (avec Arize) : niveau débutant, gratuit à l'inscription pendant la bêta de la plateforme, 15 leçons (vidéos, labs, quiz noté), 6 exemples de code, 1 devoir noté, durée 2 h 16 à 2 h 36 selon les pages, certificat réservé à l'abonnement PRO. Trois types d'évaluateurs (code, LLM-juge, annotation humaine) et une leçon « Improving your LLM-as-a-judge ». Aucune mention de métrique d'accord entre juge et humain. Dernière mise à jour : 16 juil. 2026.
   - source : « Evaluating AI Agents », https://www.deeplearning.ai/courses/evaluating-ai-agents
   - éditeur : DeepLearning.AI | date : mise à jour 2026-07-16 | consulté 2026-10-20 | confiance : moyenne | classe : offre
6. Weights & Biases « LLM apps: Evaluation » : environ 2 h, gratuit ; programme : bases de l'évaluation, vérifications programmatiques vs LLM, alignement, construction d'un juge LLM automatique. Page non ouverte (404 au fetch), données issues du résumé de recherche seulement.
   - source : https://wandb.ai/site/courses/evals/ (extrait de recherche)
   - éditeur : Weights & Biases | date : non indiquée | consulté 2026-10-20 | confiance : basse | classe : offre
7. DeepLearning.AI « Evaluating and Debugging Generative AI » (avec W&B) : cours court intermédiaire d'environ 50 min, gratuit seulement pendant une période limitée selon la page.
   - source : https://www.deeplearning.ai/short-courses/evaluating-debugging-generative-ai (extrait de recherche)
   - éditeur : DeepLearning.AI | date : non indiquée (probablement ancien, non vérifié) | consulté 2026-10-20 | confiance : basse | classe : offre
8. Le « Evaluation Guidebook » de Hugging Face (Clémentine Fourrier, avec Thibaud Frere, Guilherme Penedo, Thomas Wolf) est gratuit, publié le 3 déc. 2025 selon un agrégateur ; il couvre benchmarks automatiques, évaluation humaine, évaluation par LLM, reproductibilité des scores ; outils cités : lighteval, lm_eval, HELM, Argilla. C'est un guide de lecture : aucun exercice ni évaluation de l'apprenant trouvé. La page HF elle-même n'a pas chargé.
   - source : https://www.beri.net/learning/hf-llm-evaluation-guidebook (agrégateur) ; Space : https://huggingface.co/spaces/OpenEvals/evaluation-guidebook
   - éditeur : Hugging Face (via beri.net) | date : 2025-12-03 | consulté 2026-10-20 | confiance : basse à moyenne | classe : format
9. Autres cohortes Maven « AI Evals » : Product Faculty (2 semaines, 2 750 USD, modules stratégie d'éval, conception de jeux de données, rubriques, évaluation automatisée) ; School of AI (format 2 jours + 2, dont LLM-juge et monitoring). Le marché de cohortes payantes est donc fragmenté.
   - source : résultats de recherche Maven, https://maven.com/product-faculty/ai-evals-for-ai-operators-pms-engineers-by-product-faculty ; https://maven.com/the-school-of-ai/ai-evals-for-engineers-product-managers
   - éditeur : Maven | date : non indiquée (début février/avril, année non précisée) | consulté 2026-10-20 | confiance : basse | classe : offre
10. Offres francophones : seules des formations généralistes sur le RAG/LLM trouvées (Lefebvre Dalloz Compétences ; The Intelligence Academy, RAG en coaching individuel de 15 h). Un guide de 2026 affirme qu'une bonne formation devrait inclure jeux d'évaluation et tests de régression de prompts. Aucune formation dédiée à l'évaluation de LLM n'a été trouvée en France.
    - source : https://www.the-intelligence-academy.com/formations/formation-rag ; https://www.the-intelligence-academy.com/blog/formation-llm-guide-complet
    - éditeur : The Intelligence Academy | date : 2026 (guide) | consulté 2026-10-20 | confiance : basse | classe : offre
11. Principe : les « difficultés désirables » (Bjork, 1992) sont des conditions plus lentes ou plus coûteuses à court terme mais meilleures pour la rétention et le transfert ; la récupération en mémoire (retrieval practice) en est un exemple. Condition : la difficulté doit viser la compétence cible et l'apprenant doit avoir les prérequis, sinon elle ne fait que consommer de l'attention. Sources secondaires seulement (blogs, synthèses).
    - source : « Desirable Difficulty: Theory and application of intentionally challenging learning », https://vivo.weill.cornell.edu/display/pubid35950522 ; https://cirl.etoncollege.com/desirable-difficulties/
    - éditeur : Weill Cornell (référence de revue) ; Eton College CIRL | date : non lue | consulté 2026-10-20 | confiance : moyenne | classe : principe-pédagogique

## Tableau

| formation | éditeur | public | format | exercices | évaluation de l'apprenant | prix | date |
|---|---|---|---|---|---|---|---|
| AI Evals for Engineers & PMs | Maven / Husain & Shankar | ingénieurs, PM, responsables (déjà en train de construire) | cohorte live 8 sem., 33 sessions, enregistrements, Discord | 6 devoirs optionnels corrigés, reader 200+ p. | certificat de complétion ; pas de test noté trouvé | 4 200 USD | cohorte 10 oct.-21 nov. 2026 |
| Evaluating AI Agents | DeepLearning.AI + Arize | débutants (Python de base) | vidéos + labs, 15 leçons | 6 exemples de code, 1 devoir noté | quiz noté ; certificat PRO | gratuit (bêta) ; PRO pour certificat | MàJ 2026-07-16 |
| LLM apps: Evaluation | Weights & Biases | développeurs LLM | cours en ligne ~2 h | non vérifié | non vérifié | gratuit | non daté |
| Evaluating and Debugging Generative AI | DeepLearning.AI + W&B | intermédiaire | cours court ~50 min | non vérifié | non vérifié | gratuit temporairement | non daté |
| Evaluation Guidebook | Hugging Face (Fourrier et al.) | praticiens / chercheurs | guide web gratuit | aucun trouvé | aucune | gratuit | 2025-12-03 |
| AI Evals (Product Faculty) | Maven | opérateurs, PM | cohorte 2 sem. | non vérifié | non vérifié | 2 750 USD | année non précisée |
| Formations RAG/LLM FR | Lefebvre Dalloz ; Intelligence Academy | professionnels | coaching 15 h ; stage | non vérifié | non vérifié | non lu | 2026 |
| Microsoft Learn / Azure AI Foundry, Google, Anthropic/OpenAI cookbooks, OpenClassrooms, Datascientest | | | | | | | non recherché (budget) |

## Pistes

- Positionnement : l'offre gratuite est surtout outils et pratiques (traçage, évaluateurs, code) ; le cours Husain/Shankar est le seul vu qui place l'analyse d'erreurs au centre, et il est payant, live et orienté équipes produit. Un espace libre plausible : entraînement au jugement avec retour immédiat, hors cohorte. À confirmer par un inventaire plus large.
- À emprunter : la boucle lecture de traces, note de première erreur, regroupement, taux, priorisation (constat 4) ; le regroupement par un LLM relu par l'humain peut servir d'exercice de critique.
- À faire mieux : calcul d'accord juge/humain et annotation par l'apprenant, absents des pages lues (constats 2 et 5), avec correction automatique ; une évaluation de l'apprenant autre qu'un certificat de complétion.
- Pédagogie : prévoir des difficultés ciblées (décider avant de voir la correction) et des prérequis explicites ; ajouter de la calibration de la confiance (non sourcée ici).
- Langue : l'absence de formation française dédiée (constat 10) est un argument pour le français, à vérifier.

## Cherché sans trouver

- Avis d'apprenants indépendants du cours Husain/Shankar (seulement des pages commerciales ou affiliées) ; aucune rétrospective sur ce qui manque. Rien sur Reddit, HN ou LinkedIn n'a été remonté.
- Syllabus détaillé du cours Husain/Shankar (11 leçons) : seules les deux premières leçons ont été vues via un post tiers ; l'usage explicite d'open/axial coding dans le cours n'est pas confirmé par la page officielle.
- Pages ouvertes de W&B (404), du guide HF (chargement vide), de Microsoft Learn, Google, cookbooks Anthropic/OpenAI, OpenClassrooms, Datascientest, DeepLearning.AI « Building and Evaluating Advanced RAG » et « Automated Testing for LLMOps » : non consultées.
- Sources primaires (articles de recherche) sur retrieval practice, worked examples, calibration de la confiance : non trouvées ; seules des synthèses secondaires pour les difficultés désirables. La recherche sur les worked examples (effet des exemples résolus) reste à faire.
- Données sur l'évaluation de l'apprenant (QCM, projet) pour la plupart des cours.
