## Synthèse

**À faire, en bref.** Le module 1 peut démarrer tout de suite sur des données publiques et libres :

- **HelpSteer3 filtré sur le français** : 818 items en CC-BY-4.0, 1 à 3 notes individuelles par item [7][90] ;
- **MT-Bench human judgments** en complément : 960 paires notées par au moins 2 juges, en anglais, avec des données brutes non filtrées [11][90].

Aucune source ne fournit de « seuil d'accord standard » pour un juge [20][21]. La décision sur les seuils du banc `slm-quality-bench` revient donc bien à Anaël. La recherche lui donne un protocole et des repères, pas un chiffre. Pour le juge Foundry de novembre, seuls les modèles OpenAI en **Data Zone EU** garantissent un traitement en UE [81][82].

**Les trois constats qui portent cette réponse**

1. **Le défaut des données est la matière du cours.** HelpSteer3 ne publie que les notes les plus concordantes. Son κ de 0,86 à 0,89 est donc gonflé par construction [7]. MT-Bench publie un accord brut qui passe de 63 % à 81 % selon le traitement des égalités [12]. Et aucun juge LLM ne passe l'alt-test sur MT-Bench ni sur SummEval [30]. Les jeux disponibles servent donc à enseigner exactement le point aveugle diagnostiqué : on ne valide jamais l'instrument de mesure.
2. **Valider un juge consiste à suivre un protocole, pas à atteindre un seuil.** Les sources convergent sur les éléments suivants [23][25][26][27][30] :
   - accord brut **et** π ou κ, TPR et TNR, matrice de confusion ;
   - protocole d'accord déclaré à l'avance ;
   - validation par dimension et par niveau (item ou système) ;
   - comparaison au plafond humain (alt-test : ω ≥ 0,5) ;
   - tests de biais (position, longueur, auto-préférence) [31][33][34].
3. **Les métriques des outils du marché sont peu validées.** La faithfulness de RAGAS s'auto-valide à 0,95, mais n'atteint que 66,9 % d'exactitude chez un tiers [40][44]. Les évaluateurs Foundry, envisagés pour l'hébergement, ne publient aucune validation face à des humains [41]. La compétence du module 1 s'applique donc directement aux outils de production.

**La plus grosse réserve.** Le français est mince : 818 items à l'accord surestimé. Aucun autre jeu public français à notes multiples n'a été trouvé, et compar:IA n'a qu'un vote par item [15][90]. Pour montrer un désaccord humain réel en français, il faudra probablement **faire annoter un petit jeu par plusieurs personnes**, par exemple les collègues de l'atelier ou les sorties du pilote.

**En plus :**

- **Certifications** : aucune certification reconnue ne porte spécifiquement sur l'évaluation de LLM. Dans l'écosystème Microsoft, AI-300 (GenAIOps, 10-15 % sur l'évaluation, en anglais) est la plus alignée [101].
- **Dérive** : c'est le prolongement naturel du module 1, car le juge est lui-même un instrument bruité et versionné [122][123][128].
