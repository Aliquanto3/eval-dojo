# Carte d'outils du module 1 et exercice des métriques du marché

## Gabarit d'une carte « quel outil pour quel geste »

Chaque module aura sa carte. Le lot 1 ne livre que celle du module 1. Pour chaque geste du module, la carte donne :

| Champ | Contenu |
|---|---|
| Geste | L'acte d'évaluation, par exemple « vérifier qu'un juge s'accorde avec l'humain » |
| Outil | Le nom et le lien de la documentation lue |
| Ce qu'il calcule vraiment | La métrique exacte et ce qu'elle ne voit pas |
| État | Actif, racheté, en cours de rachat ou abandonné, avec la date du relevé |
| Mini-exercice | Une question précalculée, corrigée sans clé |

La carte est datée. Elle se relit à chaque vague de veille (`docs/pistes-veille.md`).

## Carte du module 1 (relevé du 2026-12-20)

| Geste | Outil | Ce qu'il calcule vraiment | État |
|---|---|---|---|
| Aligner un juge sur des étiquettes humaines | LangSmith « Align Evaluator » | Un score d'alignement égal au **pourcentage d'accord brut**, sur une vingtaine d'exemples équilibrés conseillés. Il ne corrige pas le hasard et ne sépare pas TPR et TNR | Produit actif |
| Comparer des juges entre eux | Kiln « Compare Judges » | Kendall τ par défaut, ou Spearman, Pearson, MAE, MSE. Rien sur l'accord corrigé du hasard ni sur TPR et TNR | Application et bibliothèque actives (MIT) |

## Exercice des métriques du marché (CAP-4)

1. **Sur le pilote**, avec les étiquettes d'Anaël et les verdicts précalculés des 6 juges, plus un juge fictif qui répond toujours « vrai » :
   - calculer l'accord brut, le τ de Kendall, le kappa ou π de Scott, puis TPR et TNR avec Wilson ;
   - expliquer par écrit pourquoi 88 % d'accord brut coexiste avec un kappa nul ;
   - dire ce que le score de LangSmith et le τ de Kiln auraient laissé passer.
2. **Point de cours** : sur des étiquettes binaires, le τ-b de Kendall est égal au coefficient phi. Le τ mesure donc une association, et non un accord corrigé du hasard.
3. **Sur MT-Bench**, en jugement par paires : refaire le calcul, avec et sans les égalités.

Les valeurs attendues sont calculées une fois, vérifiées par des tests, puis livrées précalculées.
