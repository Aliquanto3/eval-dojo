# EvalDojo — idée forgée, reprise du 2026-12-20

**Statut.** Ce fichier remplace `../eval-dojo/forged-idea.md` (2026-10-20). Les décisions d'Anaël du 2026-12-20 sont acquises. Les autres décisions sont celles de cette reprise. Les points marqués **« à Anaël »** ont été arbitrés par lui le 2026-12-20 (fin du fichier). Sources : recherche `planning-artifacts/research/technical-etat-de-l-art-evaluation-llm-juges-2026-10-20/research.md` (R1 à R8 et mise à jour du 2026-12-20) et `slm-quality-bench`, `docs/spec/juge-et-calibration.md` et `docs/mesures/` (calibration du pilote, 2026-10-25 à 2026-12-16).

## Problème réel (inchangé)
Anaël ne sait ni défendre ni relire les choix d'évaluation de ses projets : décisions et code rédigés par Claude, option recommandée prise dans ~95 % des cas. Positionnement du 2026-10-20 : niveau ~2/4, bonne option reconnue 79 %, réponse produite seul 29 %. Point aveugle transversal : ne jamais valider l'instrument de mesure. EvalDojo forme au **jugement**. Le code est délégué aux agents ; le contenu et les décisions d'évaluation passent par Anaël.

## Acquis du 2026-12-20 (décisions d'Anaël)
- Application agnostique du fournisseur de modèles et de l'hébergeur ; plusieurs fournisseurs utilisables. La contrainte « juge dans Azure Foundry, sur une plateforme d'entreprise avec SSO » est abandonnée : Foundry n'est plus qu'un fournisseur parmi d'autres.
- Première cible : exécution locale sur le PC d'Anaël ; seuls les appels de LLM sortent. L'hébergement pour d'autres apprenants vient plus tard, sans plateforme imposée.
- Les juges d'EvalDojo et les données du module 1 suivent les nouveaux résultats de `slm-quality-bench`.

## 1. Les rôles du juge et leurs candidats

Quatre rôles, qui n'ont ni les mêmes risques ni les mêmes contraintes. Un même modèle peut tenir plusieurs rôles, mais chaque rôle a sa propre liste.

| Rôle | Ce qu'il fait | Ce qui compte | Candidats | Règle |
|---|---|---|---|---|
| **A. Juge étudié** | Ses verdicts sont l'objet du module 1 : l'apprenant les confronte aux étiquettes humaines | Variété et défauts réels. Un juge médiocre est un bon matériau | Verdicts **précalculés** du banc sur le pilote : `opus` (Opus 5.5), `mimo` (MiMo-V2.6-Pro), `haiku` (Haiku 5.5), `gemini-decision` (Gemini Decision 2), `kev-4b-q4`, `d1-3b-q4` ; puis tout juge des prochaines campagnes. Sur les jeux publics : verdicts calculés une fois par 3 ou 4 juges du rôle B | Aucun appel en direct. Chaque verdict porte modèle, date, hash du prompt et version de la grille |
| **B. Juge d'exercice** | Lancé par l'apprenant sur sa propre grille, pour mesurer lui-même l'accord | Coût faible, sortie structurée, plusieurs familles pour voir l'effet du fournisseur, clé de l'apprenant | Cloud : Haiku 5.5 (Anthropic, 0,10 / 0,50 $ par M ; indulgent au pilote : 7 faux acceptés sur 12), Gemini Decision 2 (Google, 0,10 $ par M en entrée ; meilleur séparateur mesuré, AUC 0,981 ; préversion au nom non daté), MiMo-V2.6-Pro (Xiaomi, 0,435 / 0,87 $), gpt-5-mini (OpenAI, en direct ou par Azure). Local sans clé : Kev-4B Q4 par `llama-server` (AUC 0,835, tient sur la RTX 3050), Gemma 4 E4B par Ollama | Pas de juge par défaut unique. L'application affiche la **fiche d'instrument** du juge choisi : calibration connue, date, version, ou « non mesuré » |
| **C. Correcteur** | Note les réponses libres de l'apprenant (seuil de fin de module 1,5/2) | Justesse avant tout : il décide de la fin d'un module. Volume faible (quelques dizaines de réponses), donc coût négligeable. Version épinglée | Panel de deux familles : **Opus 5.5** et **gpt-5.5** (ou le modèle phare OpenAI épinglé du moment). Repli : MiMo-V2.6-Pro comme second avis bon marché | Un item ne compte comme réussi que si les deux notes atteignent 1,5. Écart d'au moins 1 point : l'item est marqué « non tranché », Anaël lit les deux justifications. Exclus : préversions et noms non datés (Gemini Decision 2) |
| **D. Examinateur d'entretien** | Mène la simulation d'entretien de 10 min (persona recruteuse) | Questions pertinentes sur un cas inédit. Il ne note pas lui-même | Opus 5.5 ou gpt-5.5, d'une autre famille que celle qui a préparé le cas | La transcription est notée par le correcteur (rôle C) |

**Pourquoi le correcteur n'est pas choisi sur la calibration du banc.** Le banc juge des critères fermés de rédaction en français. Le correcteur note des explications ouvertes sur l'évaluation. Rien ne garantit qu'un bon juge du premier cas soit bon dans le second. La calibration du banc sert donc de présélection, pas de preuve. Le correcteur est validé sur sa propre tâche : premier jeu d'essai, les réponses libres de la passation du 2026-10-20, dont Anaël confirme d'abord les notes provisoires. La validation complète du correcteur sera le dernier exercice du module 1 : Anaël y applique au correcteur de sa propre application le protocole du point 5.

**Prochaines campagnes de `slm-quality-bench`.** EvalDojo s'y branche par import, sans code propre au banc.
- **Contrat d'import** : EvalDojo lit les étiquettes `qb.label/1`, les jugements par juge et `calibration-report.json`, désignés par identifiant de campagne et commit. Un nouveau juge calibré entre automatiquement dans le rôle A. Il n'entre dans les rôles B ou C que par une décision consignée.
- **Ce que le banc devrait produire en plus** (demande à porter dans son dépôt, **à Anaël**) :
  - au moins 30 réponses fausses étiquetées, par tirage stratifié ;
  - un sous-ensemble de 60 critères étiquetés par 3 personnes au moins (voir le point 4) ;
  - les rejeux `opus-replay` et `gemini-decision-replay`, pour mesurer la stabilité ;
  - dans le rapport de calibration : TPR, TNR, π de Scott et l'intervalle de confiance de l'écart de biais.
- **Règle de suivi** : à chaque campagne, la liste des candidats des rôles B et C est relue. Un juge retiré ou dont la version change (cas réel : `gpt-4.1-mini`, retiré le 2027-04-14) sort de la liste. Ses verdicts restent dans le rôle A comme cas de dérive.

## 2. Déroulé : local, puis hébergé

1. **Local, un seul utilisateur (jusqu'à la fin du module 1).** L'application tourne sur le PC d'Anaël, sans authentification. Les clés sont lues par fournisseur dans un `.env` non versionné. Chaque appel de LLM est journalisé : fournisseur, modèle, version, hash du prompt, tokens, coût. Chaque lancement porte un plafond de dépense. Le **mode précalculé**, sans clé, existe dès la V1 : il sert le rôle A, les jeux publics et les futurs apprenants.
2. **Atelier, facultatif.** Sur le PC d'Anaël en réseau local, ou en mode précalculé.
3. **Hébergé, pour d'autres apprenants.** Déclenché quand le module 1 est terminé et qu'au moins un apprenant extérieur le demande. L'application est livrée dans un conteneur, déployable chez n'importe quel hébergeur. L'identité est externe (OIDC, fournisseur au choix), jamais faite maison. L'apprenant apporte sa clé, ou travaille en mode précalculé. Par défaut, pas de clé côté serveur : ni coût porté, ni conditions d'usage d'un fournisseur à revendre. Les réponses libres sont des données personnelles : effaçables. Le choix du fournisseur du correcteur hébergé se refait à cette étape, résidence des données comprise (options UE : Mistral en direct, modèles OpenAI en Data Zone EU chez Azure). L'industrialisation reste un second objectif d'apprentissage, qui peut attendre.

**Architecture (à reprendre par `bmad-architecture`).** Une interface de fournisseur et trois adaptateurs : Anthropic, compatible OpenAI (OpenAI, Azure, MiMo, Mistral, Ollama, `llama-server`) et Gemini. Les outils d'évaluation du marché restent remplaçables : Promptfoo a été racheté, Arize est en cours de rachat, OpenAI Evals est fermé. Le passage du local à l'hébergé se fait sans réécriture.

## 3. Dérive et évaluation d'agents

- **Dérive : un fil, pas un module à part.**
  - **Module 1** : le juge est un instrument bruité. Exercice de test-retest sur les rejeux du banc ; écart minimal à interpréter.
  - **Module 2 (juges)** : dérive du juge. Versions épinglées, régression fantôme, certification d'une nouvelle version avec peu d'étiquettes [197], recalibrage. Cas réels : nom non daté de Gemini Decision 2, retrait de `gpt-4.1-mini`, Langfuse qui change d'évaluateur sans prévenir.
  - **Dérive des entrées et du corpus** (Evidently, échantillonnage en ligne) : dans le pipeline transversal, après le module RAG.
  - EvalDojo applique la règle à lui-même : chaque note garde la version du juge, et aucune tendance ne traverse un changement de juge.
- **Évaluation d'agents : module 6, après le fine-tuning.**
  - Son cas d'étude : `agent-cost-kit`, avec de vraies traces de `dev-story`, `second-avis` et `reviewer`, et des mesures de coût et de défauts trouvés.
  - Une leçon en entre dès le module 1 : **le harnais fait partie de l'instrument** (à modèle fixe, le harnais seul fait varier un score jusqu'à 29,9 points [193][194]).
  - La méthode « traces, puis annotation, puis jeu de référence » (open et axial coding) est enseignée au module 2 et réutilisée au module 6.
- **Ordre des modules** : 1 Mesurer la mesure ; 2 Juges (avec la dérive du juge) ; 3 RAG (`librarian-bench`) ; 4 Données ; 5 Fine-tuning (`service-public-slm-fine-tuning`, en local : le fine-tuning en libre-service d'OpenAI est fermé) ; 6 Agents. Pipeline et production en transversal.

## 4. Données du module 1

| Étage | Jeu | Leçon portée |
|---|---|---|
| Comprendre | **MT-Bench human judgments** (anglais, CC-BY-4.0 ; 960 paires notées par au moins 2 juges, 400 par au moins 3) | Correction du hasard : l'accord brut passe de 63 à 81 % selon qu'on compte ou non les égalités ; aucun juge ne passe l'alt-test |
| Comprendre | **HelpSteer3 Multilingual, partie française** (818 items, CC-BY-4.0 ; items à une seule note écartés) | Biais de sélection caché : seules les 3 notes les plus concordantes sont publiées, l'accord est donc gonflé |
| Juger | **Pilote de `slm-quality-bench`** : 100 étiquettes d'Anaël (88 vraies, 12 fausses), verdicts de 6 juges ; questions de rédaction non privées | Diagnostiquer une vraie décision d'Anaël (seuils du 2026-10-25), voir le point 5 |
| Juger, puis fil rouge | **Jeu français multi-annotateurs** : 60 critères du pilote ou des campagnes suivantes, 30 jugés vrais et 30 jugés faux par le consensus des juges, étiquetés à l'aveugle par Anaël et **au moins deux autres personnes francophones** | Plafond humain réel, α de Krippendorff, alt-test (3 annotateurs et 50 items au minimum). Le même jeu sert au banc, qui n'a aujourd'hui qu'un annotateur |

- SummEval d'origine (8 annotateurs) n'entre que si la licence du fichier d'annotations est établie.
- Avant toute spec, charger le parquet de HelpSteer3 pour vérifier l'échelle des notes individuelles (5 minutes).
- Avant l'étape hébergée, vérifier la licence des sorties de chaque modèle du pilote avant de les redistribuer.
- Recruter les deux annotateurs est une ressource **à Anaël**. Sans eux, le module 1 garde un seul annotateur en français, et le plafond humain ne s'enseigne que sur des données anglaises.

## 5. Protocole et seuils

**Protocole de validation d'un juge** : enseigné, appliqué aux juges du banc et au correcteur d'EvalDojo.
1. **Déclarer avant de calculer** : unité, étiquettes admises (vrai, faux, indécidable), traitement des sorties invalides et des indécidables, règle de décision.
2. **Qualifier d'abord la référence humaine** : α de Krippendorff dès 2 annotateurs. Par convention : 0,800 pour des étiquettes fiables, 0,667 pour des conclusions provisoires.
3. **Rapporter** :
   - matrice de confusion ;
   - TPR et TNR avec intervalle de Wilson ;
   - accord brut **et** π de Scott ;
   - résultats par type de critère et par groupe (Qwen ou non), avec l'intervalle de confiance de l'écart.
4. **Taille** : au moins 30 cas positifs et 30 négatifs, par tirage stratifié ; viser une centaine par mode d'échec.
5. **Plafond humain** : alt-test dès 3 annotateurs (ω ≥ 0,5 ; ε de 0,15 pour des annotateurs qualifiés).
6. **Biais** :
   - position et longueur, pour un juge par paires ;
   - auto-préférence : juge d'une autre famille que le générateur ;
   - écart entre groupes.
7. **Stabilité** : au moins 3 rejeux sur le jeu de calibration. Aucun écart inférieur au bruit mesuré n'est interprété.
8. **Version** : modèle daté, hash du prompt et version de la grille sur chaque verdict. L'ancien et le nouveau juge tournent en parallèle avant toute bascule.
9. **Grille réglée sur un jeu de développement**, puis testée une seule fois sur un jeu tenu à part.

**Seuils du banc : décision d'Anaël, produite par le module 1.** Les seuils du 2026-10-25 (accord ≥ 0,95, biais Qwen ≤ 5 pts) restent en vigueur jusqu'à la note de décision du module 1. Anaël l'écrit sans brouillon de Claude : c'est le troisième critère de fin de module. Cette reprise ne propose donc pas de chiffres. Elle fixe la forme de la règle et les faits que la note doit traiter :
- **Forme de la règle** : un seuil par erreur qui coûte (TNR et TPR, jugés sur la borne basse de leur intervalle), un test d'écart entre groupes plutôt qu'un écart brut, et une stabilité mesurée.
- **Faits à traiter** (calculs de cette reprise sur les chiffres publiés du banc) :
  - avec 88 % d'étiquettes vraies, un juge qui répond toujours « vrai » obtient 88 % d'accord. Le seuil de 0,95 laisse passer un juge qui accepte 5 réponses fausses sur 12 ;
  - Opus refuse les 12 réponses fausses, mais la borne basse de Wilson de 12 sur 12 est de 76 % : son TNR n'est pas établi ;
  - avec 50 réponses par groupe, un désaccord vaut 2 points. L'écart de Gemini Decision 2 (+6 pts : 100 % contre 94 %) a un intervalle de confiance d'environ −2 à +16 pts (Newcombe). Le rejet du 2026-12-16 repose sur un seul désaccord, à l'intérieur du bruit ;
  - la référence n'a qu'un annotateur : aucun plafond humain.

**Seuils d'EvalDojo (inchangés).** Réponse libre ≥ 1,5/2 sur chaque item moyen et difficile, selon la règle du panel du rôle C ; aucune erreur à confiance 3. Ces seuils sont provisoires tant que le correcteur n'est pas validé (point 1).

## 6. Certification

- **AI-300 n'est plus l'objectif.** Il était choisi pour son alignement sur Foundry et sur une plateforme d'entreprise, contrainte abandonnée. L'évaluation n'y pèse que 10 à 15 %, et l'examen est en anglais seulement.
- **L'objectif d'EvalDojo est un portfolio de preuves** : notes de décision, preuves de fin de module, et une contribution publiable. Exemple : la validation indépendante d'un évaluateur du marché (faithfulness de RAGAS, Groundedness de Foundry), qui n'existe pas aujourd'hui (R6).
- Les blueprints d'AWS AIP-C01 (domaine 5, le plus explicite), de Databricks (section 6, 12 %, sur MLflow) et d'AI-300 servent de **grille de couverture**.
- Une certification ne se passe que si le marché visé la demande : choix **à Anaël**, au moment de cibler des employeurs, d'après leur cloud.

## 7. Pistes de la veille concurrentielle (ajout du 2026-12-20)

Source : `docs/veille-concurrence-2026-12-20.md` et `docs/pistes-veille.md` (vague du 2026-12-20). Les outils du marché ne remplacent pas le cours : ils en deviennent l'objet d'étude.

| Piste | Module | Premier lot | Contenu retenu |
|---|---|---|---|
| **1. Accord brut, τ, kappa, TPR/TNR** | 1 | Oui | Sur les mêmes étiquettes précalculées, l'apprenant calcule le score d'alignement de LangSmith (accord brut), le Kendall τ de Kiln, puis le kappa et le couple TPR/TNR, et explique l'écart. Données : **pilote du banc d'abord** (88 % de « vrai » : un juge qui dit toujours « vrai » a 88 % d'accord brut et un kappa nul), puis MT-Bench. Point de cours : sur des étiquettes binaires, le τ-b se ramène au coefficient phi. Aucun outil intégré |
| **2. Carte « quel outil pour quel geste »** | Chaque module | Carte du module 1 et gabarit | Pour chaque geste du module : l'outil, ce qu'il calcule vraiment, son état (actif, racheté, abandonné, date du relevé) et un mini-exercice précalculé. Module 1 : LangSmith « Align Evaluator », Kiln « Compare Judges ». Les cartes des modules 2 à 6 arrivent avec leur module |
| **3. Écran d'annotation pour l'open coding** | 2, réutilisé au 6 | Non | Verdict binaire, critique écrite, regroupement en modes d'échec. Module 2 sur les réponses du banc, module 6 sur les traces d'`agent-cost-kit`. **Dès le premier lot**, le format d'une annotation est fixé (unité, verdict binaire, critique, annotateur, version de grille, date) : les annotateurs du jeu français étiquettent dans un tableur et leurs étiquettes s'importent sans conversion |
| **4. Visionneuse de verdict** | 1 | Oui | En lecture seule, sur les verdicts précalculés : prompt, sortie, justification du juge, modèle daté, hash du prompt, version de grille et fiche d'instrument sur un seul écran. Sert au diagnostic de cas sur le pilote et à la leçon « le harnais fait partie de l'instrument ». Si un champ manque à l'import, il s'affiche « absent » et devient une demande au banc |
| 5. Export JSONL/YAML | — | Non | Réservé à l'étape hébergée |

## Inchangé depuis le 2026-10-20
- Deux étages par module : Comprendre (exposé et QCM), puis Juger (réponse libre d'abord, diagnostic de cas, vraie évaluation).
- Positionnement adaptatif réutilisable (`../eval-dojo/positionnement/`).
- Fin d'un module : nouvelles questions ; réponse libre ≥ 1,5/2 ; aucune erreur à confiance 3 ; simulation d'entretien de 10 min ; note de décision écrite par Anaël sans brouillon de Claude.
- Module 1 « Mesurer la mesure », fil rouge de l'application.

## Rejeté
- (2026-10-20) Un QCM seul pour se positionner ; un contenu généré par Claude puis validé ; une authentification maison ; l'industrialisation tout de suite.
- Un juge unique pour tous les rôles : le correcteur et le juge d'exercice n'ont ni les mêmes risques ni les mêmes coûts.
- Choisir le correcteur sur la seule calibration du banc : ce n'est pas la même tâche.
- Des seuils du banc proposés par Claude : ce serait le brouillon que le module 1 interdit.
- La dérive comme module séparé : elle prolonge la validation du juge.
- L'évaluation d'agents dans les premiers modules : elle disperserait l'effort avant le module 1.
- AI-300 comme objectif.

## Arbitrages d'Anaël (validés le 2026-12-20)
1. **Annotateurs** : Anaël cherche deux personnes francophones pour étiqueter 60 critères à l'aveugle (environ 1 h chacune). Action d'Anaël, en cours.
2. **Demande au banc** : les ajouts du point 1 sont portés dans `slm-quality-bench` avant sa prochaine campagne (étiquettes fausses stratifiées, sous-ensemble multi-annotateurs, rejeux, TPR/TNR et intervalle du biais).
3. **Certification** : pas d'objectif de certification dans EvalDojo.
4. **Point d'étape : 2027-02-28.** On y vérifie les critères du module 1 et on y décide de la suite. Ce n'est pas une deadline, mais il garde l'effet d'échéance.
5. **Pistes de la veille concurrentielle** (point 7) : écran d'annotation au module 2, réutilisé au 6, hors premier lot, avec le format d'annotation fixé dès le premier lot ; visionneuse de verdict au module 1, dans le premier lot ; dans le premier lot aussi, la piste 1 et la carte d'outils du module 1 ; piste 1 sur le pilote d'abord, puis MT-Bench.

## À vérifier
- ~~L'échelle des notes individuelles de HelpSteer3~~ : vérifiée le 2026-12-20 (aperçu du Hub, config `preference`) : chaque annotateur donne un entier de −3 à +3 (signe = réponse préférée, valeur = force) avec une justification écrite ; trois annotateurs par item sur les lignes vues. Le module 1 doit donc traiter une échelle ordinale à 7 niveaux (α de Krippendorff ordinal, ou passage au signe pour un accord binaire). Reste : la licence des annotations de SummEval.
- Que les verdicts de `slm-quality-bench` portent le prompt et la justification du juge (condition de la visionneuse, point 7).
- `temperature` et `logprobs` réels des GPT-6 et de gpt-5.5 : contradiction dans la documentation, appel de test à faire.
- La licence de redistribution des sorties des modèles du pilote.
- La tenue du correcteur sur les réponses de la passation du 2026-10-20.
