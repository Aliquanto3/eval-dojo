# d2 – Validation des juges LLM et métriques (recherche r1-1, consulté 2026-10-20)

Note : résumés issus de pages d'abstract et d'un moteur de recherche ; les PDF complets n'ont pas pu être lus (PDF de l'alt-test illisible via l'outil). Les détails de l'alt-test (epsilon, seuil de taux de victoire) sont donc non vérifiés.

## Constats

1. **Il n'existe pas de seuil de kappa standard et établi pour accepter un juge.** Une heuristique circule (kappa < 0,40 : revoir la rubrique ; >= 0,61 : confiance pour décisions importantes), attribuée par MLflow à une « évaluation à grande échelle » non identifiée : seconde main.
   - source : MLflow, articles « llm judgment criteria », https://mlflow.org/articles/tags/llm-judgment-criteria/ ; éditeur : MLflow ; date : non précisée (2026) ; consulté 2026-10-20 ; confiance : basse ; classe : seuil.
2. **L'accord brut surestime la qualité** : sur MT-Bench, écart de 33,8 à 41,3 points entre accord brut et kappa de Cohen ; un juge à 85 % d'accord peut avoir un kappa d'environ 0,45 (rapporté de seconde main).
   - source : même page MLflow ; éditeur : MLflow ; date : non précisée ; consulté 2026-10-20 ; confiance : basse ; classe : métrique.
3. **Le protocole de calcul de l'accord compte autant que la métrique** (Rao & Callison-Burch). Traitement des abstentions et sorties invalides, échelle et pooling changent le résultat : cascade, exactitude 0,8735 en excluant les abstentions (2 886 paires, kappa 0,7470) contre 0,5343 en les gardant comme 3e classe (4 718 paires) ; benchmark de rubriques (223 dialogues, 9 critères, 2 007 décisions, 24 configurations) : kappa de -0,067 à 0,068 selon protocole pour une exactitude de 0,551 à 0,899. Pour un verdict binaire, Pearson, Spearman, Kendall tau-b, phi et MCC sont la même statistique (en rapporter plusieurs n'apporte aucune confirmation) ; le kappa de Cohen n'en diffère que par un facteur de désaccord de marges (taux de verdicts positifs de chaque côté). Checklist en 11 points : échelle et cible, table de confusion, taux de positifs humain et juge, règles d'abstention/invalide/égalité avec couverture, méthode d'agrégation, unité de rééchantillonnage ; métrique indéfinie = NA, pas 0. Limite : preuve issue d'une reconstruction et d'un benchmark.
   - source : « Agreement Metrics for LLM-as-Judge Evaluation: What to Report and Why », https://www.alphaxiv.org/abs/2606.00093 (arXiv 2606.00093) ; éditeur : arXiv / UPenn ; date : 2026-07-31 ; consulté 2026-10-20 ; confiance : moyenne (préprint récent) ; classe : métrique, protocole.
4. **Le kappa se lit avec la matrice de confusion, la prévalence des classes et le plan d'échantillonnage** (déséquilibre de classes).
   - source : « How to Calibrate an LLM-as-a-Judge ... Cohen's Kappa », https://oneuptime.com/blog/post/2026-08-31-calibrate-llm-judge-cohens-kappa/markdown (via résultats de recherche) ; éditeur : OneUptime (blog) ; date : 2026-08-31 ; consulté 2026-10-20 ; confiance : basse ; classe : métrique.
5. **Hamel Husain : traiter le juge comme un classifieur binaire et rapporter TPR et TNR séparément** (l'accord brut trompe quand les échecs sont rares : un juge qui répond toujours « Pass » atteint 95 % si 5 % échouent). Pas de seuil fixe ; l'exemple Honeycomb dépasse 90 % d'accord après trois itérations (résultat, pas cible). Tailles : découverte ~30 exemples ; validation ~100 exemples par mode d'échec ; sous 60, intervalles de confiance trop larges ; découpage 10-20 % few-shot, 40-45 % dev, 40-45 % test, 30-50 exemples par étiquette en dev et test ; prompt gelé puis test exécuté une seule fois. L'article ne mentionne pas le kappa.
   - source : « Using LLM-as-a-Judge For Evaluation: A Complete Guide », https://hamel.dev/blog/posts/llm-judge/ ; éditeur : Hamel Husain (blog) ; date : 2024-10-29 (modifié 2026-09-01) ; consulté 2026-10-20 ; confiance : moyenne (praticien) ; classe : protocole, seuil.
6. **Alt-test (Calderon, Reichart, Dror)** : procédure statistique qui, avec un sous-ensemble modeste d'exemples annotés, justifie de remplacer des annotateurs humains par un LLM ; introduit une mesure interprétable pour comparer des LLM-juges. 10 jeux de données (langage et vision-langage), 6 LLM, 4 techniques de prompt ; GPT-4o meilleur que les modèles ouverts testés ; la qualité varie selon le prompt ; les LLM « peuvent parfois » remplacer les humains. Détails (epsilon, taux de victoire, leave-one-annotator-out) : non vérifiés ; code : https://github.com/nitaytech/AltTest.
   - source : « The Alternative Annotator Test for LLM-as-a-Judge », https://arxiv.org/abs/2501.10970 ; éditeur : arXiv (préprint) ; date : 2025-01-19 (v4 2025-08-08) ; consulté 2026-10-20 ; confiance : haute (résumé), basse (détails) ; classe : protocole (plafond humain).
7. **Judging the Judges (Thakur et al.)** : 13 juges, 9 modèles évalués ; seuls les meilleurs et plus grands juges s'alignent raisonnablement, et restent sous l'accord inter-humains ; écart de score jusqu'à 5 points avec les humains ; l'accord en pourcentage seul est insuffisant (juges à fort accord mais scores très différents) ; sensibilité à la complexité et à la longueur du prompt, tendance à la clémence ; pour classer les 9 modèles, les petits juges et même une métrique lexicale donnent un signal raisonnable (niveau système contre item).
   - source : https://arxiv.org/abs/2406.12624 ; éditeur : arXiv / GEM2 2025 (workshop ACL, pp. 404-430) ; date : 2024-06-18, publié 2025-07 ; consulté 2026-10-20 ; confiance : haute ; classe : protocole, biais-mesure.
8. **JUDGE-BENCH (Bavaresco et al.)** : 20 jeux de données annotés, 11 LLM ; l'accord varie fortement selon modèle, jeu de données, propriété évaluée, expertise des annotateurs, texte humain ou généré ; recommandation : valider les LLM contre des jugements humains avant usage. Métriques et chiffres non lus.
   - source : « LLMs instead of Human Judges? », https://arxiv.org/abs/2406.18403 ; éditeur : arXiv / ACL 2025 (conférence principale) ; date : 2024-06-26 (v3 2025-06-02) ; consulté 2026-10-20 ; confiance : haute ; classe : protocole.
9. **Who Validates the Validators (Shankar et al.)** : outil EvalGen ; « dérive des critères » : il faut des critères pour noter, mais noter aide à raffiner les critères ; certains critères dépendent des sorties observées. Implique une validation itérative de la rubrique et du juge.
   - source : https://arxiv.org/abs/2404.12272 ; éditeur : arXiv (cs.HC) ; date : 2024-04-18 ; consulté 2026-10-20 ; confiance : haute ; classe : protocole.
10. **PoLL (Verga et al.)** : un panel de plusieurs petits modèles de familles disjointes bat un seul grand juge sur 3 configurations de juge et 6 jeux de données, avec moins de biais intra-modèle et un coût plus de 7 fois inférieur.
    - source : https://arxiv.org/abs/2404.18796 ; éditeur : arXiv ; date : 2024-04-29 ; consulté 2026-10-20 ; confiance : haute ; classe : biais-mesure, mitigation.
11. **Biais mesurés (CALM, 12 biais, 6 juges)**, en taux de robustesse RR (plus haut = moins affecté). Position (2 réponses) : ChatGPT 0,566, GPT-4-Turbo 0,818, GPT-4o 0,776, Claude-3.5 0,832, Qwen2-72B 0,760 ; avec 3-4 réponses la plupart passent sous 0,5. Verbosité : RR 0,884 à 0,977. Biais de foule (90 % de majorité) : 0,623 à 0,800. Sentiment (peur appliquée à la meilleure réponse) : 0,238 à 0,639. Auto-préférence : taux d'erreur de 1,16 % (GPT-4-Turbo) à 16,1 % (Qwen2-72B). Autorité (citation URL) : 0,700 à 0,884. Chaîne de pensée : gain d'exactitude d'environ 0,7 point (GPT-4-Turbo) à 7 points (GLM-4). Valeurs du tableau 7 (colonnes du tableau 4 mal alignées) ; 30 000 caractères non lus ; modèles de 2024.
    - source : « Justice or Prejudice? Quantifying Biases in LLM-as-a-Judge », https://arxiv.org/html/2410.02736v2 ; éditeur : arXiv (préprint) ; date : 2024-10-03 ; consulté 2026-10-20 ; confiance : moyenne ; classe : biais-mesure.
12. **Dimensionner l'échantillon humain** : la pratique courante (échantillon de commodité, seuil d'accord) est rarement justifiée ; kappa pondéré expert-LLM de 0,17 à 0,86 sur 21 dimensions d'empathie (valider par dimension). Proposition : estimateur doublement robuste (le LLM note tout, les humains un sous-échantillon), calcul du nombre de relectures pour une puissance cible, plus d'humains là où le LLM est difficile à prédire. Pas de tailles chiffrées dans le résumé.
    - source : « Augmenting Human Evaluation with LLM Judges: How Many Human Reviews Do You Need? », https://www.alphaxiv.org/abs/2605.16354 ; éditeur : arXiv (J. P. Kim) ; date : 2026-05-08 ; consulté 2026-10-20 ; confiance : moyenne ; classe : protocole.

## Protocole de validation type

1. Définir la tâche et la rubrique, en attendant qu'elles évoluent après lecture des sorties (dérive des critères) (constat 9).
2. Faire annoter par des experts : ~30 exemples pour découvrir, ~100 par mode d'échec pour valider, avec assez de chaque classe ; sous 60, intervalles trop larges (constat 5). Dimensionner par puissance si possible (constat 12).
3. Découper en few-shot, dev, test ; geler le prompt ; lancer le test une seule fois (constat 5).
4. Déclarer le protocole d'accord avant calcul : échelle, abstentions, sorties invalides, égalités, agrégation (constat 3).
5. Rapporter table de confusion, TPR et TNR séparés, kappa avec prévalence, jamais l'accord brut seul (constats 2, 3, 4, 5).
6. Situer le juge par rapport à un plafond humain : accord inter-humains, alt-test (constats 6, 7).
7. Distinguer niveau item et niveau système : un juge faible peut classer correctement des systèmes (constat 7).
8. Mesurer les biais (position par inversion d'ordre, verbosité, auto-préférence, sentiment, autorité) ; atténuer par panel de familles différentes et chaîne de pensée (constats 10, 11).
9. Valider par dimension, pas seulement en agrégé (constat 12). Revalider à chaque changement de modèle ou de prompt (déduction, non sourcée).

## Pistes

- Lire le PDF de l'alt-test (epsilon, taux de victoire, nombre d'annotateurs) ou le dépôt https://github.com/nitaytech/AltTest.
- Lire JUDGE-BENCH et Thakur et al. en HTML pour les kappa et corrélations item contre système.
- Retrouver la source originale du seuil 0,40 / 0,61 (probablement Landis & Koch 1977, non vérifié).
- Lire AlpacaEval à longueur contrôlée, WMT Metrics, SummEval ; documentation Anthropic, OpenAI, Google, Microsoft, NIST.

## Cherché sans trouver

- Seuil de kappa publié et consensuel pour accepter un juge : non trouvé (seulement l'heuristique de seconde main, constat 1).
- Recommandations NIST, Anthropic, OpenAI, Google, Microsoft : non consultées (budget).
- Méta-évaluation de métriques (WMT Metrics, SummEval), question 5 : non couverte.
- Paradoxe du kappa, alpha de Krippendorff, Scott's pi, Fleiss : aucune source lue ; seule la dépendance à la prévalence est sourcée (constats 3, 4).
- Contrôle de longueur AlpacaEval, comparaison paire contre absolu : non couverts.
- Requête de recherche sur Hamel Husain (TPR/TNR) sans résultat pertinent ; page lue directement.
