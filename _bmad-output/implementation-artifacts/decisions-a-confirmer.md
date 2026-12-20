# Décisions à confirmer par Anaël

Questions de protocole, de méthode ou de publication relevées pendant le run. Une story concernée n'est fusionnée qu'après validation, sauf mention « non bloquant ».

| # | Date | Story | Question | Choix provisoire | Bloquant ? | Réponse |
|---|---|---|---|---|---|---|
| 1 | 2026-12-21 | 10.2 | La story donne une moyenne de 9,8 verdicts différents par paire ; les six paires (9, 10, 10, 9, 9, 12) donnent exactement 59/6 ≈ 9,83. | Valeur exacte 59/6 figée dans `packs/`, test sur l'arrondi 9,8 ; corriger le texte de la story en « ≈ 9,83 » | Non | |
| 2 | 2026-12-21 | 10.2 | Tests sur le pilote réel (`opus` → 12/875, `gemini-decision` → None) écrits d'après le contrat d'import mais jamais joués : `QUALITY_BENCH_DATA` n'est pas posée sur le poste. | Sautés sans la variable | Non (à jouer au réveil) | |
| 3 | 2026-12-21 | 8.2 | Verdicts d'un apprenant (`learner_run`) : AD-9 ne prévoit comme source de `dedup_key` que `bench_commit` ou `pack_id`. Deux runs du même juge sur la même grille et le même pack auraient la même clé, le second serait refusé comme doublon. Faut-il ajouter l'identifiant du run à la clé ? | Formule AD-9 littérale (aucun `learner_run` importé dans ce sprint) ; à trancher avant l'epic qui fait tourner les juges de l'apprenant | Non pour ce sprint | |
