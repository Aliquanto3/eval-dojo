# Données et formats du lot 1

## Jeux de données

| Étage | Jeu | Leçon portée |
|---|---|---|
| Comprendre | **MT-Bench human judgments** : anglais, CC-BY-4.0, 960 paires notées par au moins 2 juges, dont 400 par au moins 3 | La correction du hasard : l'accord brut vaut 63 % ou 81 % selon qu'on compte ou non les égalités, et aucun juge ne passe l'alt-test |
| Comprendre | **HelpSteer3, partie française** : CC-BY-4.0, 818 items ; les items à une seule note sont écartés | Un biais de sélection caché : seules les 3 notes les plus concordantes sont publiées, ce qui gonfle l'accord |
| Juger | **Pilote de `slm-quality-bench`** : 100 étiquettes d'Anaël (88 vraies, 12 fausses), verdicts de 6 juges, questions de rédaction non privées | Le diagnostic d'une vraie décision : les seuils du 2026-10-25 |
| Juger, puis fil rouge | **Jeu français multi-annotateurs** : 60 critères tirés du pilote ou des campagnes suivantes (30 jugés vrais et 30 jugés faux par le consensus des juges), étiquetés à l'aveugle par Anaël et au moins deux autres personnes francophones | Le plafond humain réel, l'α de Krippendorff et l'alt-test (minimum : 3 annotateurs et 50 items). Ce jeu sert aussi au banc |

- **Échelle de HelpSteer3**, vérifiée le 2026-12-20 dans la configuration `preference` : chaque annotateur donne une note entière de −3 à +3, dont le signe désigne la réponse préférée et la valeur la force de la préférence, avec une justification écrite. Les lignes consultées comptent 3 annotateurs par item. Il s'agit d'une échelle ordinale à 7 niveaux.
- **Faits du pilote**, à faire retrouver par l'apprenant :
  - un juge qui répond toujours « vrai » obtient 88 % d'accord ;
  - Opus refuse les 12 réponses fausses, mais la borne basse de Wilson pour 12 sur 12 est de 76 % ;
  - l'écart de Gemini Decision 2 (+6 points, soit 100 % contre 94 %) a un intervalle de confiance d'environ −2 à +16 points (méthode de Newcombe). Avec 50 réponses par groupe, un seul désaccord vaut 2 points : le rejet du 2026-12-16 repose sur un désaccord unique, à l'intérieur du bruit ;
  - la référence n'a qu'un seul annotateur.

## Contrat d'import du banc

- Le lot 1 lit trois éléments : les étiquettes `qb.label/1`, les jugements par juge et `calibration-report.json`. Ils sont désignés par l'identifiant de la campagne et le commit du banc.
- Il ne contient aucun code propre au banc : un format inconnu est refusé, jamais deviné.
- Ce que le banc doit produire en plus (demande validée le 2026-12-20, portée dans `slm-quality-bench`) :
  - au moins 30 réponses fausses étiquetées, tirées par tirage stratifié ;
  - un sous-ensemble de 60 critères étiqueté par au moins 3 personnes ;
  - les rejeux `opus-replay` et `gemini-decision-replay` ;
  - dans le rapport de calibration : TPR, TNR, π de Scott et l'intervalle de confiance de l'écart de biais.

## Champs d'un verdict (visionneuse, CAP-5)

`judge_id`, `model` (daté), `provider`, `date`, `prompt_hash`, `rubric_version`, `prompt` (texte), `output` (sortie jugée), `verdict`, `rationale` (justification), `campaign_id` et `bench_commit`. Un champ que l'import ne fournit pas reste vide dans les données et s'affiche « absent » à l'écran.

## Format d'une annotation (import depuis un tableur)

Ce format est fixé dès le lot 1 pour trois usages : les étiquettes du jeu français, les annotations du module 2 (open coding) et celles du module 6.

| Colonne | Contenu |
|---|---|
| `item_id` | Identifiant de l'unité annotée (critère, réponse ou trace) |
| `annotator_id` | Pseudonyme de l'annotateur |
| `label` | `true`, `false` ou `undecidable` |
| `critique` | Critique écrite, facultative au lot 1 et obligatoire en open coding |
| `rubric_version` | Version de la grille utilisée |
| `annotated_at` | Date ISO |
| `blind` | `true` si l'annotateur ne voyait pas les verdicts des juges |

Règles d'import :
- une ligne sans `item_id`, sans `annotator_id` ou avec un `label` hors de la liste est refusée, et l'import en donne le motif ;
- un doublon (même item, même annotateur, même version de grille) est refusé.
