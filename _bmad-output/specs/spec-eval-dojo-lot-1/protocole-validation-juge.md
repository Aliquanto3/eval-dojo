# Protocole de validation d'un juge

Ce protocole est enseigné dans le module 1. Il s'applique aux juges du banc et au correcteur d'EvalDojo (CAP-14).

1. **Déclarer avant de calculer** : l'unité, les étiquettes admises (vrai, faux, indécidable), le traitement des sorties invalides et des indécidables, et la règle de décision.
2. **Qualifier d'abord la référence humaine** : calculer l'α de Krippendorff dès 2 annotateurs. Par convention, 0,800 permet de tenir les étiquettes pour fiables, et 0,667 ne permet que des conclusions provisoires.
3. **Rapporter** :
   - la matrice de confusion ;
   - TPR et TNR, chacun avec son intervalle de Wilson ;
   - l'accord brut **et** le π de Scott ;
   - les résultats par type de critère et par groupe (Qwen ou non), avec l'intervalle de confiance de l'écart.
4. **Taille** : au moins 30 cas positifs et 30 cas négatifs, obtenus par tirage stratifié ; viser une centaine par mode d'échec.
5. **Plafond humain** : faire l'alt-test dès 3 annotateurs (ω ≥ 0,5 ; ε de 0,15 pour des annotateurs qualifiés).
6. **Biais** :
   - position et longueur, pour un juge par paires ;
   - auto-préférence, d'où un juge d'une autre famille que le modèle générateur ;
   - écart entre groupes.
7. **Stabilité** : au moins 3 rejeux sur le jeu de calibration. Aucun écart inférieur au bruit mesuré ne doit être interprété (CAP-10).
8. **Version** : chaque verdict porte le modèle daté, le hash du prompt et la version de la grille. Avant toute bascule, l'ancien et le nouveau juge tournent en parallèle. Leçon à enseigner dès le module 1 : **le harnais fait partie de l'instrument**. À modèle fixe, le harnais seul fait varier un score jusqu'à 29,9 points (recherche du projet, références [193] et [194]). CAP-5 sert à montrer cette leçon.
9. **Grille** : elle est réglée sur un jeu de développement, puis testée une seule fois sur un jeu tenu à part.

## Note de décision sur les seuils du banc (CAP-13)

- Anaël l'écrit seul, sans brouillon de Claude, et l'application n'en suggère aucun chiffre.
- La règle de la note prend une forme imposée :
  - un seuil par type d'erreur coûteuse (TNR et TPR), jugé sur la borne basse de son intervalle ;
  - un test d'écart entre groupes plutôt qu'un écart brut ;
  - une stabilité mesurée.
- La note doit traiter les faits du pilote listés dans `donnees-et-formats.md`.
