## Enseignements croisés

1. **L'opposition item / système traverse trois dimensions.** Un juge médiocre au niveau de l'item peut bien classer des systèmes :
   - en validation de juges : Thakur, où une métrique lexicale suffit pour classer [23] ;
   - en recherche documentaire : UMBRELA, κ 0,31-0,37 mais τ 0,87-0,94 [51] ;
   - en RAG : ARES, τ 0,91-0,97 [49].

   Ce bon classement se dégrade **en tête de classement et hors domaine** (τ 0,51 sur le top 20 [52] ; 0,28-0,38 hors domaine [49]). C'est un concept fédérateur pour l'application : toujours dire à quel niveau on valide.
2. **Valider le juge n'est pas un acte unique.** Plusieurs constats se combinent :
   - le juge est bruité même à température 0 [121][122] ;
   - les modèles GPT-5.x de Foundry n'exposent ni `temperature` ni `logprobs` [85] : la variance doit être *mesurée* par répétition, pas réglée ;
   - Langfuse change silencieusement de version d'évaluateur [129] ;
   - un changement de version du juge déplace les scores [128].

   Le module 1 (valider l'instrument) débouche donc sur la dérive (le revalider dans le temps), en passant par l'architecture : juge épinglé et versionné.
3. **La validation du juge a un coût humain chiffrable.** Les sources se recoupent sur l'ordre de grandeur :

   | Approche | Nombre d'items humains | Source |
   |---|---|---|
   | Husain | environ 100 par mode d'échec | [25] |
   | Alt-test | 50 à 100 items, au moins 3 annotateurs | [30] |
   | ARES (PPI) | 150 à 300 annotations | [49] |
   | Arize | 20 à 50 exemples | [55] |

   Pour EvalDojo, cela fixe la taille d'un exercice d'annotation réaliste.
4. **Le français manque partout** : jeux de données [90], formations [70], certifications (AI-300, AWS, Databricks sans français) [101][106]. C'est un espace libre pour EvalDojo, mais aussi une contrainte de contenu : les cas français devront souvent être produits et annotés en interne.
5. **Le choix du juge Foundry découle du module 1, pas seulement du catalogue.**
   - Un juge d'une **autre famille** que le générateur limite l'auto-préférence [34][39].
   - Un panel de familles différentes réduit les biais [36].
   - En Data Zone EU, les deux familles disponibles sont OpenAI et, d'après un tracker tiers, Mistral-Large-3 [82][84]. Elles forment un panel possible et conforme.

Les preuves contraires sont intégrées dans les sections, aucune passe red team n'ayant été lancée : auto-validation contre évaluation par des tiers (section 3), stabilité contre justesse (section 7).

## Recommandations

| # | Recommandation | Confiance | Alimente |
|---|---|---|---|
| R1 | **Données du module 1** : HelpSteer3-Preference filtré sur le français (818 items, en écartant ceux à une seule note) comme fil rouge ; MT-Bench human (960 paires, au moins 2 juges) pour un calcul sur données brutes ; SummEval d'origine (8 notes par résumé) pour un α à 8 annotateurs. Afficher la réserve de sélection de HelpSteer3 comme leçon | Haute (licences, comptes) ; l'échelle exacte des notes individuelles de HelpSteer3 reste à vérifier | Spec / PRD du module 1 |
| R2 | **Prévoir un petit jeu français annoté par plusieurs personnes**, 50 à 100 items par au moins 3 annotateurs (ordre de grandeur de l'alt-test), tiré des sorties du pilote. C'est le seul moyen d'avoir un désaccord réel en français | Moyenne (déduite du manque) | Brief / PRD |
| R3 | **Protocole de validation à enseigner et appliquer au banc** : déclarer le protocole d'accord, rapporter accord brut, π ou κ, TPR/TNR et matrice de confusion, valider par dimension, alt-test (ω ≥ 0,5, ε selon le profil des annotateurs), α ≥ 0,667 sur les étiquettes humaines avant usage, tests de position, de longueur et d'auto-préférence, mesure du bruit test-retest. **Les seuils chiffrés du banc restent une décision d'Anaël**, à justifier avec ces repères | Haute (protocole) ; aucun seuil sourcé | Note de décision du module 1 ; `slm-quality-bench` |
| R4 | **Juge Foundry** : deux candidats en Data Zone EU. **gpt-4.1-mini** : non-raisonnement, `temperature` disponible, 0,44 / 1,76 $ par million de tokens ; logprobs à vérifier. **gpt-5.4-mini ou gpt-5.5** : plus forts, sans `temperature` ni logprobs. Mistral-Large-3 en second juge d'une autre famille. Écarter Claude tant que la politique de l'organisation hébergeuse sur le Global Standard n'est pas connue. Prix à reconfirmer dans le calculateur | Moyenne (prix de source tierce ; logprobs non vérifiés) | Architecture (fournisseur interchangeable) |
| R5 | **Pédagogie** : reprendre la méthode Husain/Shankar (open/axial coding, critique écrite, TPR/TNR, découpage dev/test) et combler les manques observés : calcul d'accord par l'apprenant, annotation corrigée automatiquement, évaluation autre qu'un QCM. Les principes cités (effet de test, inversion de l'expertise, calibration) soutiennent les choix déjà faits : réponse libre d'abord, confiance 1-3 | Moyenne (sources pédagogiques non lues en entier ; transfert au jugement non démontré) | UX / PRD |
| R6 | **Module RAG** : exercice « valider un évaluateur du marché » (Groundedness de Foundry ou faithfulness de RAGAS) sur RAGTruth ou HaluBench, puis ARES/PPI pour l'intervalle de confiance avec un petit échantillon humain | Haute (sources primaires) | Epics, module RAG |
| R7 | **Dérive** : l'intégrer comme prolongement du module sur les juges (bruit test-retest, versionnage, rejeu d'un jeu de référence, échantillonnage en ligne). La passer au crible de `bmad-forge-idea`, comme Anaël l'envisage | Moyenne | Nouvelle forge d'idée |
| R8 | **Certification** : viser AI-300 (en anglais, aligné sur Foundry et GenAIOps) ; prendre les objectifs d'AWS AIP-C01 (tâche 5.1) et de Databricks (section 6) comme grille de compétences pour vérifier la couverture de EvalDojo. Aucune certification ne valide en profondeur la validation de métriques ni les jeux d'évaluation : les preuves du portfolio restent nécessaires | Haute (guides officiels) | Brief (objectif personnel) |

## Questions ouvertes

| Question | Comment y répondre |
|---|---|
| Échelle des notes individuelles de HelpSteer3 (-3 à +3 ?), exemple d'item français | Charger le parquet localement et inspecter (5 min) |
| gpt-4.1-mini expose-t-il les logprobs dans Foundry ? | Appel de test sur un déploiement |
| Prix officiels Foundry en Data Zone EU | Calculateur Azure ou portail |
| Politique de l'organisation hébergeuse sur Claude en Global Standard (Sweden Central) | Question au juridique ou à la DSI de cette organisation |
| Licences du fichier d'annotations SummEval, de JUDGE-BENCH et de TopicalChat-USR | Contacter les auteurs ou lire les fichiers LICENSE |
| Validation indépendante des évaluateurs Foundry | Aucune trouvée : EvalDojo pourrait la produire (exercice R6) |
| Phoenix, Promptfoo, DeepEval : fonction d'alignement juge/humain ? | Lire la documentation actuelle |
| Prix et date de retrait d'AI-102 ; prix d'AI-300 en France ; détail de l'IAPP AIGP ; poids réel de la section Databricks | Pages officielles par pays ou support |
| Textes intégraux des sources pédagogiques et de Krippendorff, Landis & Koch, Feinstein & Cicchetti | Lecture en bibliothèque ou par DOI avant de citer dans le contenu du cours |
