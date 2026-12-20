# d1 — Jeux publics à annotations humaines multiples (r1-1)

Consulté 2026-10-20. Budget : 15 appels. Les dates de publication ne sont pas affichées sur la plupart des dataset cards lues ; les dates d'articles viennent des cards ou d'un snippet de recherche (confiance moyenne). Éditeur = hébergeur de la page (Hugging Face ou GitHub).

## Constats

- **HelpSteer3 : licence CC-BY-4.0 ; 3 à 5 annotateurs par item ; annotations individuelles publiées.**
  Preference : 40 476 items. Feedback : 40 821. Chaque item Preference contient jusqu'à 3 préférences individuelles avec score et justification. Seules les 3 annotations les plus concordantes sont conservées : le désaccord est tronqué, ce qui biaise le calcul d'un plafond humain. Environ 7 000 annotateurs. Accord non rapporté sur la card.
  source : « nvidia/HelpSteer3 », https://huggingface.co/datasets/nvidia/HelpSteer3 · éditeur : Hugging Face (NVIDIA) · date : non affichée (articles associés : mars et mai 2025) · consulté 2026-10-20 · confiance : haute · classe : licence, annotations, statistique
- **HelpSteer3 inclut le français, mais sa part est mal documentée.**
  La card cite EN, ZH, KO et « +11 » langues (28 valeurs de langue dans le viewer) sans détail. Un snippet de recherche rapporte (Table 6 de arXiv 2503.04378) : français environ 10,4 % du Feedback et 11,3 % de l'Edit, dans les sous-ensembles Coding et Multilingual. Article non lu : non vérifié à la source primaire.
  source : « HelpSteer3: Human-Annotated Feedback and Edit Data… », https://arxiv.org/pdf/2503.04378 (via snippet de recherche) · éditeur : arXiv (NVIDIA) · date : mars 2025 (selon la card) · consulté 2026-10-20 · confiance : basse · classe : langue
- **HelpSteer3-Preference : accord publié, kappa de Cohen pondéré 0,890 (ensemble) et 0,857 (sous-ensemble multilingue).**
  Chiffres issus d'un snippet de recherche sur la Table 2 de l'article, non lus directement. À vérifier.
  source : « HelpSteer3-Preference… », https://arxiv.org/pdf/2505.11475 (via snippet) · éditeur : arXiv · date : mai 2025 (16 mai selon la card) · consulté 2026-10-20 · confiance : moyenne · classe : accord
- **HelpSteer2 : CC-BY-4.0, anglais seul, 21 362 lignes, 3 annotateurs minimum (jusqu'à 5), moyenne d'environ 3,41 ; annotations individuelles dans le sous-ensemble « disagreements ».**
  Kappa pondéré d'helpfulness de 0,706 après correction des consignes (0,465 au départ), selon un snippet sur arXiv 2406.08673 (non lu). Le passage de 0,465 à 0,706 est un bon cas pédagogique.
  source : « nvidia/HelpSteer2 », https://huggingface.co/datasets/nvidia/HelpSteer2 · éditeur : Hugging Face (NVIDIA) · date : non affichée (article 2024) · consulté 2026-10-20 · confiance : haute (licence, structure), moyenne (kappa) · classe : licence, accord
- **MT-Bench human judgments : CC-BY-4.0, anglais, 3,36k lignes « human » et 2,4k « gpt4_pair ».**
  Chaque ligne porte un identifiant de juge (ex. « expert_17 », « author_2 ») et un gagnant : annotations par juge probablement publiées. Nombre d'annotateurs par item non indiqué. Annotateurs : surtout des étudiants de niveau master/doctorat experts du domaine. Accord annoncé : plus de 80 % entre humains comme entre humains et GPT-4 ; taux brut, non corrigé du hasard.
  source : « lmsys/mt_bench_human_judgments », https://huggingface.co/datasets/lmsys/mt_bench_human_judgments · éditeur : Hugging Face (LMSYS) · date : non affichée · consulté 2026-10-20 · confiance : haute (licence, taille), moyenne (annotations par juge, déduites du viewer) · classe : licence, annotations, accord
- **SummEval : MIT ; 100 articles × 16 modèles = 1 600 résumés ; 8 annotations par résumé (5 crowd + 3 experts) ; anglais.**
  Quatre dimensions : cohérence, consistance, fluidité, pertinence. La publication des scores individuels n'est pas confirmée (un fichier d'annotations « alignées » est cité). La version MTEB sur Hugging Face est réduite à 100 lignes, MIT. Pas de statistique d'accord sur les pages lues ; article arXiv 2007.12626 non lu.
  source : « Yale-LILY/SummEval », https://github.com/Yale-LILY/SummEval ; https://huggingface.co/datasets/mteb/summeval · éditeur : GitHub (Yale LILY) ; Hugging Face (MTEB) · date : non affichée (article 2020) · consulté 2026-10-20 · confiance : haute (licence, structure), basse (annotations brutes) · classe : licence, annotations
- **JUDGE-BENCH (Bavaresco et al. 2024) : 20 tâches, 27 identifiants de jeux ; le code calcule l'alpha de Krippendorff entre humains et le kappa de Cohen humain-modèle.**
  Très aligné avec le besoin. Aucune licence sur la page du dépôt : à vérifier dans LICENSE ; chaque jeu source garde sa licence. Contient des jeux à jugements multiples (ex. DICES expert vs crowd), du WMT en-de et zh-en. Pas de français repéré. Valeurs d'accord non lues.
  source : « dmg-illc/JUDGE-BENCH », https://github.com/dmg-illc/JUDGE-BENCH · éditeur : GitHub (DMG-ILLC) · date : non affichée (article 2024) · consulté 2026-10-20 · confiance : moyenne · classe : licence, accord
- **Seahorse (Google) : CC-BY-4.0, SANS français.**
  Six langues : de, es-ES, en-US, ru, tr, vi. 96K résumés, 9 systèmes, 6 questions de notation. Un dossier « duplicates » contient les items annotés plusieurs fois (notes individuelles probables, à confirmer). Pas d'accord sur la page. L'hypothèse du brief (français inclus) est infirmée.
  source : « google-research-datasets/seahorse », https://github.com/google-research-datasets/seahorse · éditeur : GitHub (Google Research) · date : non affichée · consulté 2026-10-20 · confiance : haute (langues, licence) · classe : langue, licence
- **OpenAssistant oasst2 : Apache-2.0 ; environ 135k messages ; 35 langues annoncées (EN, ES, RU + 32) ; rang et labels (qualité, humour, etc.) avec comptes par valeur.**
  Plusieurs annotateurs par message, mais agrégés en compteurs (`labels` avec `count`, `review_count`) : pas d'identité d'annotateur sur la card, donc un alpha entre annotateurs précis est limité. Le français est présent ; sa part n'est pas indiquée sur la card.
  source : « OpenAssistant/oasst2 », https://huggingface.co/datasets/OpenAssistant/oasst2 · éditeur : Hugging Face (OpenAssistant) · date : messages de février à août 2023 · consulté 2026-10-20 · confiance : moyenne · classe : licence, langue, annotations
- **Chatbot Arena conversations : prompts CC-BY-4.0, sorties de modèles CC-BY-NC-4.0 ; 33k conversations ; 96 langues ; un vote utilisateur par conversation.**
  Pas de multi-annotation par item : inutilisable pour l'accord inter-annotateurs. La clause NC gêne l'usage en entreprise. Accès soumis à conditions.
  source : « lmsys/chatbot_arena_conversations », https://huggingface.co/datasets/lmsys/chatbot_arena_conversations · éditeur : Hugging Face (LMSYS) · date : avril à juin 2023 · consulté 2026-10-20 · confiance : haute (licence), moyenne (un vote par item, déduit) · classe : licence, annotations
- **UltraFeedback : MIT mais annotations GPT-4, pas humaines.**
  Environ 64k prompts, 256k réponses, 380k annotations. À écarter pour l'accord humain ; possible contre-exemple pédagogique « annotation par LLM ».
  source : « openbmb/UltraFeedback », https://huggingface.co/datasets/openbmb/UltraFeedback · éditeur : Hugging Face (OpenBMB) · date : non affichée · consulté 2026-10-20 · confiance : haute · classe : licence, annotations
- **RAGTruth : MIT ; 2 965 instances, 17 790 réponses (7 664 avec hallucination) ; annotations manuelles de portées ; annotateurs par item et accord non indiqués sur le dépôt ; langue non précisée (exemples anglais).**
  source : « ParticleMedia/RAGTruth », https://github.com/ParticleMedia/RAGTruth · éditeur : GitHub (Particle Media) · date : non affichée · consulté 2026-10-20 · confiance : moyenne · classe : licence, statistique
- **WMT MQM human evaluation : Apache-2.0 ; en-de et zh-en seulement (2020 à 2023) ; pas de français sur la page.**
  Annotateurs : traducteurs professionnels. Nombre de raters et présence d'annotations par rater non précisés. La version Hugging Face (wmt/mqm-human-evaluation) a renvoyé 401 (non lue).
  source : « google/wmt-mqm-human-evaluation », https://github.com/google/wmt-mqm-human-evaluation · éditeur : GitHub (Google) · date : 2020 à 2023 · consulté 2026-10-20 · confiance : moyenne · classe : langue, licence

## Tableau comparatif

| jeu | licence | langue(s) | items | annotateurs/item | annotations brutes ? | accord publié | lien |
|---|---|---|---|---|---|---|---|
| HelpSteer3 (Preference) | CC-BY-4.0 | EN, ZH, KO, +11 dont FR (≈10-11 % selon l'article, non vérifié) | 40 476 | 3 à 5 (3 gardés) | oui, jusqu'à 3 par item (tronquées) | kappa pondéré 0,890 / 0,857 multilingue (via snippet) | https://huggingface.co/datasets/nvidia/HelpSteer3 |
| HelpSteer2 | CC-BY-4.0 | EN | 21 362 | 3 à 5 (≈3,41) | oui (sous-ensemble disagreements) | kappa pondéré 0,706 (via snippet) | https://huggingface.co/datasets/nvidia/HelpSteer2 |
| MT-Bench human | CC-BY-4.0 | EN | 3,36k jugements | non indiqué | probable (id de juge par ligne) | >80 % accord brut | https://huggingface.co/datasets/lmsys/mt_bench_human_judgments |
| SummEval | MIT | EN | 1 600 résumés | 8 (5 crowd + 3 experts) | non confirmé | non sur la page | https://github.com/Yale-LILY/SummEval |
| JUDGE-BENCH | non indiquée (à vérifier) ; licences des sources | EN surtout, de, zh | 20 tâches / 27 jeux | variable | selon le jeu | alpha calculé par le code, valeurs non lues | https://github.com/dmg-illc/JUDGE-BENCH |
| Seahorse | CC-BY-4.0 | de, es, en, ru, tr, vi (pas de FR) | 96K | non indiqué (dossier duplicates) | probable | non sur la page | https://github.com/google-research-datasets/seahorse |
| oasst2 | Apache-2.0 | 35 langues dont FR | ≈135k messages | plusieurs (compteurs) | agrégées en compteurs | non | https://huggingface.co/datasets/OpenAssistant/oasst2 |
| Chatbot Arena conv. | CC-BY-4.0 prompts / CC-BY-NC-4.0 sorties | 96 langues | 33k | 1 vote | non pertinent | non | https://huggingface.co/datasets/lmsys/chatbot_arena_conversations |
| UltraFeedback | MIT | EN | 64k prompts | GPT-4 (pas humain) | n/a | n/a | https://huggingface.co/datasets/openbmb/UltraFeedback |
| RAGTruth | MIT | EN (probable) | 2 965 / 17 790 réponses | non indiqué | spans, agrégation non précisée | non sur le dépôt | https://github.com/ParticleMedia/RAGTruth |
| WMT MQM | Apache-2.0 | en-de, zh-en | non lu | non indiqué | non confirmé | non | https://github.com/google/wmt-mqm-human-evaluation |

## Pistes

- Lire l'article HelpSteer3-Preference (arXiv 2505.11475) et inspecter l'échantillon français : nombre d'items FR, kappa par langue, effet de la troncature à 3 annotations sur le désaccord.
- Lire l'article HelpSteer2 (arXiv 2406.08673) : kappa par attribut. Candidat anglais le plus propre (CC-BY, annotations individuelles).
- JUDGE-BENCH : lire LICENSE et les tableaux d'alpha de l'article ; le code d'accord existe déjà.
- SummEval : vérifier que le fichier d'annotations contient les 8 notes séparées (arXiv 2007.12626).
- Français : oasst2 (Apache-2.0), mais annotations en compteurs ; voir si l'exercice peut se bâtir sur `labels.count`.
- Non examinés : JudgeBench, RewardBench, LLMBar, HANNA, TopicalChat-USR, Prometheus/Feedback Collection, BiGGen-Bench, ExpertQA, MM-Eval, Aya Evaluation Suite, WMT MQM sur Hugging Face (401).

## Cherché sans trouver

- Un jeu public en français avec notes individuelles par annotateur sur des sorties de LLM : non trouvé. Seahorse et WMT MQM (pages lues) n'ont pas de français ; HelpSteer3 en a, part exacte non vérifiée à la source.
- Nombre d'annotateurs par item pour MT-Bench human, RAGTruth, Seahorse : non indiqué sur les pages lues.
- Accord kappa/alpha publié pour SummEval, RAGTruth, MT-Bench : non trouvé sur les pages lues.
- Non cherchés faute de budget : JudgeBench, RewardBench, LLMBar, HANNA, USR, Prometheus, BiGGen-Bench, ExpertQA, MM-Eval, Aya.
