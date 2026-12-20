# Décisions à confirmer par Anaël

Questions de protocole, de méthode ou de publication relevées pendant le run. Une story concernée n'est fusionnée qu'après validation, sauf mention « non bloquant ».

| # | Date | Story | Question | Choix provisoire | Bloquant ? | Réponse |
|---|---|---|---|---|---|---|
| 1 | 2026-12-21 | 10.2 | La story donne une moyenne de 9,8 verdicts différents par paire ; les six paires (9, 10, 10, 9, 9, 12) donnent exactement 59/6 ≈ 9,83. | Valeur exacte 59/6 figée dans `packs/`, test sur l'arrondi 9,8 ; corriger le texte de la story en « ≈ 9,83 » | Non | |
| 2 | 2026-12-21 | 10.2 | Tests sur le pilote réel (`opus` → 12/875, `gemini-decision` → None) écrits d'après le contrat d'import mais jamais joués : `QUALITY_BENCH_DATA` n'est pas posée sur le poste. | Sautés sans la variable | Non (à jouer au réveil) | |
| 3 | 2026-12-21 | 8.2 | Verdicts d'un apprenant (`learner_run`) : AD-9 ne prévoit comme source de `dedup_key` que `bench_commit` ou `pack_id`. Deux runs du même juge sur la même grille et le même pack auraient la même clé, le second serait refusé comme doublon. Faut-il ajouter l'identifiant du run à la clé ? | Formule AD-9 littérale (aucun `learner_run` importé dans ce sprint) ; à trancher avant l'epic qui fait tourner les juges de l'apprenant | Non pour ce sprint | |
| 4 | 2026-12-21 | 10.3 | Bruit non mesuré : la story met « non mesuré (n rejeux sur 3 requis) » sur la ligne de chaque juge, UX-DR2 le met dans la conclusion elle-même. | Suivi du critère d'acceptation (précision par juge) ; accord au singulier pour 0 et 1 rejeu | Non | |
| 5 | 2026-12-21 | 10.3 | Affichage des points : deux décimales, arrondi au plus proche, virgule, signe explicite (« +6,86 points », bruit 12/875 → « 1,37 point »). | Tel quel ; aucune feuille de style encore, le rendu visuel « conclusion, pas erreur » ne tient qu'aux classes CSS | Non | |
| 6 | 2026-12-21 | 8.3 | Le lecteur strict refuse un dossier de rejeu dont le manifeste ne porte pas `judge.id` = nom du dossier (`opus-replay-2`…). Les manifestes réels le portent-ils ? Seul un import réel avec `QUALITY_BENCH_DATA` le dira. | Lecteur strict ; le test pilote de 10.2 échouera explicitement sinon | Non (à vérifier au réveil) | |
