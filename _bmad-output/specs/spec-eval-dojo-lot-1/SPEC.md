---
id: SPEC-eval-dojo-lot-1
companions:
  - roles-du-juge.md
  - donnees-et-formats.md
  - protocole-validation-juge.md
  - carte-outils-module-1.md
  - ../../forge/eval-dojo/positionnement/protocole.md
  - ../../planning-artifacts/architecture/architecture-EvalDojo-2026-12-20/ARCHITECTURE-SPINE.md
sources:
  - ../../forge/eval-dojo-reprise-recherche/forged-idea.md
  - ../../../docs/pistes-veille.md
  - ../../../docs/veille-concurrence-2026-12-20.md
---

> **Contrat canonique.** Ce SPEC et les fichiers de `companions:` sont le contrat complet de ce qu'il faut construire, tester et valider pour le premier lot. Les sources ne servent qu'à la traçabilité.

# EvalDojo — premier lot : le module 1 « Mesurer la mesure », en local

## Why

Une douleur à résoudre. Anaël ne sait ni défendre ni relire les choix d'évaluation de ses projets : Claude rédige décisions et code, et l'option recommandée est prise dans ~95 % des cas. Positionnement du 2026-10-20 : niveau ~2/4, bonne option reconnue 79 %, réponse produite seul 29 %, et un point aveugle transversal, ne jamais valider l'instrument de mesure. EvalDojo forme au **jugement** (décider, justifier, diagnostiquer). Le module 1 en est le fil rouge. Il débouche sur une vraie décision : les seuils d'accord et de biais de `slm-quality-bench`, dont l'analyse montre qu'ils laissent passer un juge qui accepte 5 réponses fausses sur 12. Les outils du marché affichent un accord brut (LangSmith) ou des corrélations (Kiln) : aucun n'apprend à douter du chiffre. Ce lot sert Anaël d'abord, puis d'autres apprenants en mode précalculé.

## Capabilities

- **CAP-1**
  - **intent:** L'apprenant suit l'étage Comprendre du module 1 : exposés, puis QCM à 3 options plus « Je ne sais pas », avec une justification en une phrase et une confiance de 1 à 3.
  - **success:** Chaque réponse est classée maîtrisée, fragile, lacune ou idée fausse selon la règle du protocole adopté, et le profil s'affiche par notion, sans score total.
- **CAP-2**
  - **intent:** L'apprenant passe l'étage Juger : il répond librement **avant** de voir les options, puis il choisit et justifie ; le correcteur (rôle C) note la réponse libre.
  - **success:** Un item ne compte comme réussi que si les deux correcteurs notent ≥ 1,5/2. Si leurs notes s'écartent d'au moins 1 point, l'item est marqué « non tranché » et les deux justifications sont montrées à Anaël.
- **CAP-3**
  - **intent:** L'apprenant peut repasser le positionnement adaptatif (test en deux étapes par thème) pour situer son niveau avant et après le module.
  - **success:** Une passation suit le protocole adopté (aiguillage, branches, scénarios ouverts, corrigé à la fin seulement) et produit un profil comparable à celui du 2026-10-20.
- **CAP-4**
  - **intent:** Sur les mêmes étiquettes précalculées, l'apprenant calcule l'accord brut (le score d'alignement de LangSmith), le τ de Kendall (Kiln), le kappa ou π de Scott, puis TPR et TNR avec leurs intervalles de Wilson, et il explique l'écart entre ces chiffres.
  - **success:** Sur le pilote du banc, l'exercice montre qu'un juge qui répond toujours « vrai » obtient 88 % d'accord brut et un kappa nul, et l'apprenant doit l'expliquer par écrit. L'exercice existe aussi sur MT-Bench. Les valeurs attendues sont vérifiées par des tests.
- **CAP-5**
  - **intent:** L'apprenant ouvre n'importe quel verdict précalculé dans une visionneuse en lecture seule qui réunit, sur un seul écran, le prompt, la sortie jugée, la justification du juge, le modèle (daté quand la source le date) et sa version servie, le hash du prompt, la version de la grille et la fiche d'instrument du juge.
  - **success:** Chacun des 6 juges du pilote s'ouvre dans la visionneuse. Un champ que l'import n'a pas fourni s'affiche « absent », jamais vide ni inventé.
- **CAP-6**
  - **intent:** L'apprenant consulte la carte « quel outil pour quel geste » du module 1 et fait son mini-exercice précalculé.
  - **success:** La carte suit le gabarit commun, nomme pour chaque outil ce qu'il calcule vraiment et son état daté, et son exercice se corrige sans clé.
- **CAP-7**
  - **intent:** L'apprenant lance un juge d'exercice (rôle B) de son choix sur sa propre grille, puis il mesure lui-même l'accord avec les étiquettes humaines.
  - **success:** Le juge est choisi dans la liste des candidats, sans juge par défaut. Sa fiche d'instrument (calibration connue, date, version, ou « non mesuré ») s'affiche avant le lancement, et le résultat entre dans les calculs de CAP-4.
- **CAP-8**
  - **intent:** L'application importe les campagnes de `slm-quality-bench` et les annotations humaines tenues dans un tableur, chacune au format fixé.
  - **success:** Une campagne désignée par son identifiant et son commit s'importe sans code propre au banc. Un nouveau juge calibré entre au rôle A seulement. Un fichier d'annotations au format fixé s'importe sans conversion, et une ligne invalide est refusée avec son motif.
- **CAP-9**
  - **intent:** L'apprenant qualifie la référence humaine : α de Krippendorff dès 2 annotateurs, puis plafond humain et alt-test dès 3.
  - **success:** Les calculs tournent sur MT-Bench, sur la partie française de HelpSteer3, où l'accord se mesure à la fois sur l'échelle à 7 niveaux (α ordinal) et sur le seul signe de la préférence, et, dès qu'il existe, sur le jeu français de 60 critères. Les valeurs de référence publiées sont retrouvées, par exemple l'accord brut de MT-Bench, de 63 % ou 81 % selon le traitement des égalités.
- **CAP-10**
  - **intent:** L'apprenant mesure la stabilité d'un juge par test-retest sur les rejeux du banc et en déduit l'écart minimal interprétable.
  - **success:** L'application refuse d'interpréter un écart inférieur au bruit mesuré et affiche ce bruit à côté de l'écart.
- **CAP-11**
  - **intent:** Un apprenant sans clé suit tout le module en mode précalculé.
  - **success:** Sans aucune clé configurée, les étages Comprendre et Juger fonctionnent, de même que CAP-4, CAP-5, CAP-6, CAP-9 et CAP-10. Seuls CAP-7 et la notation en direct sont indisponibles, et l'écran le dit.
- **CAP-12**
  - **intent:** Chaque appel de LLM est journalisé et borné en coût.
  - **success:** Le journal contient, pour chaque appel, le fournisseur, le modèle, la version, le hash du prompt, les tokens et le coût. Un lancement qui dépasserait son plafond de dépense s'arrête avant l'appel fautif.
- **CAP-13**
  - **intent:** Anaël termine le module 1 sur des preuves : de nouvelles questions, une simulation d'entretien de 10 minutes sur un cas inédit, menée par l'examinateur (rôle D) et notée par le correcteur (rôle C), et une note de décision sur les seuils du banc.
  - **success:** Le module est validé si trois conditions sont réunies : chaque item moyen ou difficile obtient au moins 1,5/2 selon la règle de CAP-2 ; aucune erreur n'est commise à confiance 3 ; la note de décision est déposée. Les preuves sont conservées et exportables pour le portfolio.
- **CAP-14**
  - **intent:** Le dernier exercice du module fait appliquer à Anaël le protocole de validation d'un juge au correcteur de l'application.
  - **success:** Le premier jeu d'essai est constitué des réponses libres de la passation du 2026-10-20, avec des notes confirmées par Anaël. Le résultat met à jour la fiche d'instrument du correcteur, et les seuils de CAP-2 restent marqués « provisoires » jusqu'à cette validation.

## Constraints

- Application locale, pour un seul utilisateur, sans authentification. Seuls les appels de LLM quittent le PC. Les clés de chaque fournisseur sont lues dans un `.env` non versionné.
- L'application est agnostique du fournisseur. Les familles Anthropic, compatible OpenAI (OpenAI, Azure, MiMo, Mistral, Ollama, `llama-server`) et Gemini doivent fonctionner. Le passage à l'étape hébergée doit se faire sans réécriture : conteneur, identité externe.
- Le rôle A ne fait jamais d'appel en direct. Tout verdict porte le modèle, la date, le hash du prompt et la version de la grille. Aucune tendance ne traverse un changement de juge.
- Écart au rôle A : les identifiants de modèle du banc ne sont pas datés (`claude-opus-5-5`, `gemini-decision-2`) et sont importés tels quels ; la règle du modèle daté ne s'impose qu'au rôle C (AD-3, AD-21). Un changement de version servie sous le même nom n'est donc visible que par `model_version`, fourni par `opus-rationale` seul, et une série qui en porte plusieurs s'affiche « version servie variable » (AD-7).
- Le correcteur réunit deux familles de modèles aux versions épinglées. Les préversions et les noms non datés en sont exclus.
- Rien n'entre dans l'application qu'Anaël n'ait relu et ne sache défendre. Claude ne propose ni les seuils du banc ni de brouillon de note de décision.
- Les seuils du banc du 2026-10-25 (accord ≥ 0,95, biais Qwen ≤ 5 points) restent affichés comme en vigueur jusqu'à la note de décision. La règle qui les remplacera prend une forme imposée : un seuil par type d'erreur, jugé sur la borne basse de son intervalle ; un test d'écart entre groupes ; une stabilité mesurée.
- Aucun outil du marché n'est intégré au lot 1 : CAP-4 et CAP-6 portent sur des données précalculées.
- Interface et contenus sont en français, code et identifiants en anglais. Un jeu n'entre que si sa licence est établie, attribution comprise (CC-BY-4.0).
- Les verdicts `qb.judgment/1` du banc n'ont ni le texte du prompt ni de justification, car leur juge n'en produit pas : CAP-5 les affiche « absent ». Sur le pilote, le juge `opus-rationale` (`qb.judgment/2`) fournit le prompt, la justification et la version servie du modèle. Le modèle et les empreintes du gabarit et des réglages se trouvent dans le manifeste de jugement, que l'import lit : la clé d'instrument de ces verdicts est donc complète (AD-7), dérivée du manifeste par la correspondance unique d'AD-21.
- Le socle d'architecture (`ARCHITECTURE-SPINE.md`) fixe la stack et les règles AD-1 à AD-25. Ses numéros sont cités tels quels, sans renumérotation.

## Non-goals

- Les modules 2 à 6, et avec eux l'écran d'annotation pour l'open coding (piste 3, prévu au module 2 et réutilisé au module 6), la dérive des entrées et l'évaluation d'agents.
- La saisie des annotations dans l'application : au lot 1, elles se font dans un tableur et entrent par import (CAP-8).
- Les cartes d'outils des modules 2 à 6, qui arriveront chacune avec son module.
- L'export des jeux en JSONL ou en YAML pour LangSmith, Kiln ou promptfoo (piste 5), réservé à l'étape hébergée.
- L'hébergement, l'authentification, le multi-utilisateur et les clés côté serveur.
- Tout appel ou intégration de LangSmith, Kiln, Ragas, DeepEval, promptfoo, Inspect ou Langfuse.
- Une certification.
- Le jeu SummEval, tant que la licence de ses annotations n'est pas établie.

## Success signal

- Au point d'étape du 2027-02-28, Anaël a validé le module 1 dans l'application locale selon les critères de CAP-13. Il a déposé, sans brouillon de Claude, une note qui fixe les nouveaux seuils de `slm-quality-bench` sous la forme imposée. Devant le pilote, il sait expliquer sans aide pourquoi 88 % d'accord brut ne valide pas un juge.

## Assumptions

- Le jeu français de 60 critères arrive pendant le lot, puisqu'Anaël recrute les deux annotateurs. Sinon, le plafond humain ne s'enseigne que sur des données anglaises, et le jeu français garde un seul annotateur.
- Sur des étiquettes binaires, le τ-b de Kendall est égal au coefficient phi. C'est un point de cours de CAP-4.
- Le banc livre au moins deux rejeux de plus d'`opus` (trois avec `opus-replay`) avant la story de CAP-10 : AD-15 en exige 3 pour mesurer un bruit. Ces rejeux disent aussi quelle part des 7 écarts entre `opus` et `opus-rationale` vient du gabarit. Sinon, CAP-10 s'enseigne sur des paquets publics et des exercices.

## Open Questions

- Quel modèle tient la seconde place du correcteur, à côté d'Opus 5.5 ? gpt-5.5 n'est plus présumé. Arbitrages d'Anaël du 2026-12-20 : la liste des candidats est commune avec le remplacement de MiMo dans `slm-quality-bench`, complétée par des modèles phares d'autres familles qu'Anthropic (dont un GPT-6.x et un Gemini 4 ; gpt-5.5 est écarté, la famille GPT-5 étant dépassée). Un candidat n'est admissible que sous un identifiant daté, hors préversion : les noms de Gemini 4 relevés jusqu'ici ne sont pas datés. L'appel de test des réglages (`temperature`, `logprobs`, sortie structurée) se fait une fois par modèle, pour les deux projets. La calibration du banc présélectionne, et ses verdicts entrent au rôle A. Le choix se fait par un essai comparatif de 2 ou 3 candidats sur la partie « mise au point » du jeu de CAP-14, la partie « test » restant intacte (AD-25), avant la story de notation en direct de CAP-2. Reste à arrêter la liste.
- La banque d'items et ses corrigés seront lisibles dans un dépôt public avant la passation. Faut-il un dépôt de contenu privé ou un paquet chiffré ? À trancher avant d'ouvrir le mode précalculé à d'autres apprenants.
