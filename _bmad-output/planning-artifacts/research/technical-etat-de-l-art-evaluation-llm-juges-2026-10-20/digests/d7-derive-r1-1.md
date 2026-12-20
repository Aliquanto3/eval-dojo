# D7 - Dérive en production (r1-1)

Recherche web du 2026-10-20. Sources lues (WebFetch) : 7 ; sources vues seulement dans des résultats de recherche : signalées « non lue ».

## Constats

1. **Un service LLM hébergé change de comportement en quelques mois.** GPT-4 passe de 84 % à 51 % sur l'identification de nombres premiers entre mars et juin 2023 ; baisse liée en partie à un moindre suivi des instructions ; les auteurs plaident pour une surveillance continue.
   - Source : « How is ChatGPT's behavior changing over time? », Chen, Zaharia, Zou, https://arxiv.org/abs/2307.09009
   - Éditeur : arXiv (preprint) ; publié 2023-07-18 (v3 : 2023-10-31) ; consulté 2026-10-20 ; confiance haute ; classe : source primaire (ancienne de plus de 12 mois).

2. **Le « criteria drift » existe : les critères d'évaluation se forment en notant des sorties.** Les utilisateurs ont besoin de critères pour noter, mais noter les aide à les définir ; certains critères dépendent des sorties observées.
   - Source : « Who Validates the Validators? Aligning LLM-Assisted Evaluation of LLM Outputs with Human Preferences », Shankar et al., https://arxiv.org/abs/2404.12272
   - Éditeur : arXiv ; 2024-04-18 ; consulté 2026-10-20 ; confiance haute pour la définition (page lue = résumé, pas l'article complet) ; classe : source primaire.

3. **Étude longitudinale préenregistrée (10 vagues hebdomadaires, 3 familles de modèles, 240 items, 7 200 réponses, notes humaines en aveugle) :** un modèle stable, un qui s'améliore, un qui se dégrade avec un point de rupture vers la semaine 6 (détection PELT). Un juge LLM (GPT-4-turbo) non corrigé s'accorde de façon modérée et volatile avec les humains (tau de Kendall environ 0,38-0,52) ; avec une correction hebdomadaire du biais de position (Bradley-Terry), 0,59-0,68 et moins volatil. Limites reconnues : la stabilité du juge n'est mesurée que par son accord avec les humains, pas testée directement ; incohérences dans les tableaux ; causes de la dégradation spéculatives. Recommandations : consigner l'identifiant exact du modèle, l'horodatage UTC, les paramètres de génération ; ancrer sur des notes humaines.
   - Source : « Human-anchored longitudinal comparison of generative AI with a bias-calibrated LLM-as-judge », T. Wiese, https://pmc.ncbi.nlm.nih.gov/articles/PMC12863567/
   - Éditeur : PLOS ONE 21(2) e0339920 ; 2026-02-02 ; consulté 2026-10-20 ; confiance moyenne (auteur unique, défauts internes) ; classe : source primaire revue par les pairs.

4. **Les scores d'un même juge sur la même entrée varient d'un appel à l'autre, même à température 0** (GPT-4o, GPT-4o-mini, Gemini-2.5-Flash, Claude-Haiku-4.5, Claude-Sonnet-4.5) ; le critère « complétude » fluctue le plus ; la baisse de température aide GPT-4o et Gemini, peu ou de façon incohérente les modèles Anthropic ; les modèles diffèrent en sévérité. Recommandation : surveillance, analyse robuste, évaluation hybride humain-LLM. C'est la mesure de bruit test-retest dont a besoin un module de dérive.
   - Source : « Same Input, Different Scores: A Multi Model Study on the Inconsistency of LLM Judge », F. Lau, https://arxiv.org/abs/2603.04417
   - Éditeur : arXiv (auteur unique) ; la page indique une soumission le 2026-02-04 (l'identifiant 2603 suggère mars 2026 : date à vérifier) ; consulté 2026-10-20 ; confiance moyenne ; classe : source primaire non évaluée par les pairs.

5. **Détection de dérive sur embeddings : Evidently recommande la détection par classifieur comme défaut** (comparaison de 5 méthodes : euclidienne, cosinus, classifieur, part de composantes dérivées, MMD) ; la part de composantes dérivées arrive juste derrière ; la distance euclidienne sert à suivre l'ampleur dans le temps mais exige des seuils réglés. Comparaison de l'éditeur, non indépendante.
   - Source : « Shift happens: we compared 5 methods to detect drift in ML embeddings », Filippova et Samuylova, https://www.evidentlyai.com/blog/embedding-drift-detection
   - Éditeur : Evidently AI ; 2023-05-17 (mis à jour 2025-07-16) ; consulté 2026-10-20 ; confiance moyenne (éditeur d'outil, registre promotionnel possible) ; classe : blog technique d'éditeur.

6. **Valeurs par défaut documentées d'Evidently (embeddings) :** « model » (classifieur, ROC AUC ; dérive si AUC > 0,55 au-delà de 1 000 observations, sinon au-delà du 95e centile d'un classifieur aléatoire) ; « ratio » (Wasserstein par composante, seuil 0,1, part dérivée > 0,2) ; « distance » (moyennes, euclidienne par défaut, seuil 0,2) ; MMD en option. Avertissement : pages de l'ancienne API (versions <= 0.6.7) ; la nouvelle indique « pending implementation ».
   - Source : « Embeddings drift parameters », https://docs.evidentlyai.com/user-guide/customization/embeddings-drift-parameters (non lue directement : résumé de résultat de recherche)
   - Éditeur : Evidently AI ; date non précisée ; consulté 2026-10-20 ; confiance basse ; classe : documentation officielle.

7. **Arize mesure la dérive d'embeddings par la distance euclidienne entre centroïdes** (courant vs référence). La page vise les données non structurées en général, pas les LLM ; le suivi spécifique LLM n'est confirmé que par un tutoriel tiers.
   - Source : doc Arize « embedding drift », https://www.arize.com/docs/ax/machine-learning/computer-vision/how-to-cv/embedding-drift.md (non lue directement)
   - Éditeur : Arize ; date non précisée ; consulté 2026-10-20 ; confiance basse ; classe : documentation officielle.

8. **AI Act, art. 72 :** les fournisseurs de systèmes à haut risque établissent et documentent un système de surveillance après commercialisation, proportionné ; il collecte, documente et analyse systématiquement les données de performance sur toute la durée de vie, pour vérifier la conformité continue ; il repose sur un plan intégré à la documentation technique (annexe IV). Dans la version consolidée EUR-Lex (au 2026-07-27), le modèle de plan est attendu pour le 2 septembre 2027 (la recherche web citait 2 février 2026 dans une source secondaire : écart, à confirmer au Journal officiel).
   - Source : « Article 72: Post-market monitoring by providers and post-market monitoring plan for high-risk AI systems », https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-72
   - Éditeur : Commission européenne, AI Act Service Desk ; page non datée (texte consolidé au 2026-07-27) ; consulté 2026-10-20 ; confiance haute (contenu), moyenne (calendrier) ; classe : source officielle. Ne vise que les systèmes à haut risque.

9. **NIST AI RMF, MANAGE 4.1 :** plans de surveillance post-déploiement mis en œuvre, avec recueil et évaluation des retours, recours et neutralisation, désactivation, réponse aux incidents, reprise, gestion du changement ; la surveillance régulière aide à repérer baisses de performance, attaques, comportements inhabituels. Texte fetché tronqué ; MEASURE 2.4 non vérifié sur la source primaire.
   - Source : AI RMF Playbook, fonction Manage, https://airc.nist.gov/AI_RMF_Knowledge_Base/Playbook/Manage
   - Éditeur : NIST (AI RMF Resource Center) ; date non précisée ; consulté 2026-10-20 ; confiance moyenne ; classe : source officielle, cadre volontaire non contraignant.

10. **Billet de praticien (non lu) :** une mise à jour de version du juge peut déplacer tous les scores sans changement du système évalué (« phantom regression »). Argumentaire, pas mesure.
   - Source : « LLM-as-Judge Drift: When Your Evaluator Upgrades and All Your Numbers Move », https://tianpan.co/blog/2026-04-23-llm-judge-drift-evaluator-upgrade-phantom-regression
   - Éditeur : blog personnel ; 2026-04-23 ; consulté 2026-10-20 (résultat de recherche seulement) ; confiance basse ; classe : opinion de praticien.

## Typologie

| Type de dérive | Ce qui change | Méthode de détection | Source |
|---|---|---|---|
| Entrées (requêtes, sujets) | Distribution des requêtes utilisateurs | Tests sur embeddings : classifieur (défaut Evidently), MMD, part de composantes dérivées, distance de centroïdes (Arize) | 5, 6, 7 |
| Corpus RAG | Contenu ou couverture des documents indexés | Non sourcé (même famille de tests sur embeddings + rejeu d'un jeu de requêtes) | non vérifié |
| Modèle (mise à jour silencieuse d'API) | Comportement du même service à identifiant constant | Rejeu périodique d'un jeu fixe, détection de rupture (PELT), notes humaines d'ancrage ; journaliser identifiant exact et horodatage | 1, 3 |
| Prompt | Consigne ou gabarit modifié | Non sourcé (versionnage et rejeu du jeu fixe) | non vérifié |
| Juge LLM | Version, sévérité, biais ; bruit propre à chaque appel | Test-retest du juge ; accord avec un échantillon humain suivi dans le temps ; recalibrage ; versionnage du juge | 3, 4, 10 |
| Critères humains (criteria drift) | Les critères se redéfinissent en voyant des sorties | Re-annotation humaine périodique et révision des consignes | 2 |

## Pistes

- Distinguer deux couches dans le module : dérive de la mesure (juge, critères) et dérive du système (modèle, entrées). La littérature 2026 lue (3, 4) porte surtout sur la première.
- Exercice : estimer le bruit test-retest d'un juge (étude 4) avant d'interpréter une variation ; puis rejouer un jeu fixe sur plusieurs semaines avec détection de rupture (étude 3).
- Ancrer sur un échantillon humain permanent plutôt que sur le seul juge ; versionner le juge, consigner modèle exact, horodatage UTC et paramètres.
- Détection sur embeddings : classifieur comme défaut, en précisant que le seuil 0,55 d'Evidently est un réglage d'outil, pas une norme.
- Cadre réglementaire : l'art. 72 ne concerne que le haut risque ; MANAGE 4.1 est volontaire. À présenter comme motivation, non comme exigence générale.
- Avant décision : lire les sections méthode de l'étude 3 (incohérences) et chercher une réplique indépendante.

## Cherché sans trouver

- Documentation de WhyLabs/LangKit, NannyML, Azure Foundry monitoring, Datadog LLM Observability : non consultée (budget d'appels). Non vérifié.
- Dérive du corpus RAG et dérive du prompt : aucune source consultée sur la détection spécifique.
- Cartes de contrôle / maîtrise statistique des processus appliquées aux scores de juge : aucune source trouvée.
- Taille d'échantillon, effets saisonniers : aucune source dédiée aux LLM ; non vérifié.
- Article 2024-2026 mesurant directement la dérive d'une version de juge dans le temps : non trouvé ; l'étude 3 la mesure indirectement, l'étude 4 seulement le bruit à court terme. Un article de 2026 vu dans les résultats (arXiv 2606.19544, « Reliability without Validity ... ») indiquerait ne pas avoir réévalué la stabilité dans le temps ; non lu.
- NIST MEASURE 2.4 et correspondances AI Act / ISO 42001 : seulement sur des sites tiers, non vérifiés.
