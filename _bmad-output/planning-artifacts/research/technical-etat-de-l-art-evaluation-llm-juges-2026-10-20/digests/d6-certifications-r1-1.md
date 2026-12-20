# D6 - Certifications sur l'évaluation de GenAI (r1-1)

Consulté le 2026-10-20. Classes : officiel = page/guide de l'organisme ; tiers = site de préparation, formation ou presse.

## Constats

1. AWS Certified Generative AI Developer - Professional (AIP-C01) : le domaine 5 « Testing, Validation, and Troubleshooting » pèse 11 % du contenu noté. Sa tâche 5.1 « Implement evaluation systems for GenAI » cite explicitement le LLM-as-a-Judge, l'évaluation RAG, le test de qualité de récupération, l'évaluation d'agents, la détection de dérive sémantique et du taux d'hallucination. C'est le blueprint le plus explicite sur l'évaluation parmi ceux vérifiés. L'examen compte 65 questions notées plus 10 non notées, un score de passage de 750/1000 et un modèle compensatoire.
   - Source : « AWS Certified Generative AI Developer - Professional (AIP-C01) Exam Guide » et « Content Domain 5 », https://docs.aws.amazon.com/aws-certification/latest/ai-professional-01/ai-professional-01.html (et `...-domain5.md`).
   - Éditeur : AWS. Date : non indiquée. Confiance : haute. Classe : officiel.
2. AIP-C01 : 180 min, 75 questions, 300 USD, passage en centre Pearson VUE ou en ligne surveillé. Langues et validité non vérifiées dans cette séance.
   - Source : recherche pointant la page officielle https://aws.amazon.com/en/certification/certified-generative-ai-developer-professional (résumé de recherche, page non lue directement).
   - Éditeur : AWS. Date : non indiquée. Confiance : moyenne. Classe : officiel (indirect).
3. Databricks Certified Generative AI Engineer Associate : la section « Evaluation and Monitoring » pèse 12 %. 90 min, 200 USD, surveillé en ligne, langues anglais, japonais, portugais (Brésil) et coréen (pas de français), validité 2 ans. Le guide PDF de mars 2026 n'a pas pu être lu (PDF compressé) ; les 12 % et les autres chiffres viennent de la page de certification.
   - Source : « Databricks Certified Generative AI Engineer Associate », https://www.databricks.com/learn/certification/genai-engineer-associate ; guide « Exam Guide Mar26 », https://www.databricks.com/sites/default/files/2026-03/Databricks-Certified-Generative-AI-Engineer-Associate-Exam-Guide-Mar26.pdf (titre seul confirmé).
   - Éditeur : Databricks. Date : mars 2026 (guide). Confiance : moyenne-haute. Classe : officiel.
4. NVIDIA NCP-GENL : l'évaluation pèse 7 % (« Assessing LLMs via quantitative and qualitative metrics », benchmarking, analyse d'erreurs, évaluation à grande échelle). 120 min, 60-70 questions, 200 USD, surveillé à distance, anglais, validité 2 ans. Le bouton d'inscription affichait « Coming soon ». Des sites tiers donnent des pondérations contradictoires ; ne pas s'y fier. NCA-GENL (associate) non vérifié ici.
   - Source : page NVIDIA « Generative AI LLMs Professional », https://www.nvidia.com/en-us/learn/certification/generative-ai-llm-professional/
   - Éditeur : NVIDIA. Date : non indiquée. Confiance : moyenne-haute. Classe : officiel.
5. Microsoft : AI-103 (Azure AI Apps and Agents Developer Associate) est la certification qui a remplacé AI-102 dans l'offre actuelle (la page officielle mise à jour le 2026-08-11 ne mentionne pas AI-102 ; le lien de succession exact n'est pas vérifié). Domaines : planifier/gérer une solution Azure AI, solutions GenAI et agentiques, vision, analyse de texte, extraction d'information. Aucun domaine « évaluation » dédié ; les pondérations ne sont pas confirmées officiellement (les chiffres de tiers, 30-35 % pour GenAI/agents, sont non vérifiés). 120 min, surveillé, français disponible, prix selon pays (non vérifié ; les tiers donnent 83 à 165 USD, incohérents).
   - Source : https://learn.microsoft.com/credentials/certifications/exams/ai-103/ (canonique : azure-ai-apps-and-agents-developer-associate), mise à jour 2026-08-11.
   - Éditeur : Microsoft. Confiance : haute (domaines, langues, durée) ; basse (pondérations, prix). Classe : officiel.
6. Google Cloud Professional Machine Learning Engineer : 200 USD, 2 h, 50-60 QCM, en ligne surveillé ou en centre, anglais et japonais seulement, pas de prérequis. Les six compétences (low-code, données/modèles, prototypes vers modèles, déploiement, pipelines, monitoring) ne comportent pas d'évaluation GenAI explicite sur la page ; les pondérations sont dans le PDF de guide, non lu. Validité non précisée (renvoi aux FAQ de renouvellement ; un tiers indique 2 ans, non vérifié). Google Generative AI Leader : non vérifié.
   - Source : https://cloud.google.com/learn/certification/machine-learning-engineer
   - Éditeur : Google Cloud. Date : non indiquée (mentionne la transition vers « Gemini Enterprise Agent Platform »). Confiance : haute (logistique) ; basse (part sur l'évaluation). Classe : officiel.
7. ISTQB CT-AI v2.0 : syllabus passé de 11 à 7 chapitres, réorganisé autour du cycle de vie ML, avec une couverture dédiée au test de GenAI et de LLM (test exploratoire, red teaming). Le contenu « utiliser l'IA pour tester » en est retiré. 40 QCM, 60 min, passage à 65 %, +25 % de temps en langue non native, prérequis CTFL. La v1.0 reste disponible jusqu'au 2027-04-21 (EN) et 2027-10-21 (autres langues). Les objectifs d'apprentissage détaillés n'ont pas été lus.
   - Source : « ISTQB releases CT-AI syllabus version 2.0 », https://istqb.org/istqb-releases-certified-tester-ai-testing-ct-ai-syllabus-version-2-0/ ; FAQ https://istqb.org/help/ct-ai-v2
   - Éditeur : ISTQB. Date : non indiquée. Confiance : moyenne-haute. Classe : officiel.
8. ISTQB CT-GenAI (spécialiste) porte sur le test AVEC la GenAI (prompt engineering, risques, infrastructure de test à base de LLM), pas sur l'évaluation de LLM : il ne répond donc pas au besoin. 40 QCM, 60 min, passage à 65 %, prérequis CTFL. Prix d'examen non trouvé (un prestataire autrichien affiche 1 590 EUR pour la formation, en anglais).
   - Source : https://istqb.org/istqb-certified-tester-specialist-level-testing-with-generative-ai-ct-genai-press-release/ ; https://isqi.org/ISTQB-Certified-Tester-Testing-with-Generative-AI-CT-GenAI/CT-GenAI ; https://www.etc.at/training/istqb-ct-genai/
   - Éditeur : ISTQB / ISQI / prestataire. Confiance : moyenne. Classe : officiel + tiers.
9. IAPP AIGP : 100 questions, 2 h 45 (15 min de pause), Pearson VUE en centre ou OnVUE à distance ; 649 USD membre / 799 USD non-membre, retake 475 / 625 USD. Quatre domaines (fondations de la gouvernance IA, lois/normes/cadres, gouvernance du développement, gouvernance du déploiement). Part sur la mesure/évaluation de modèles : non vérifiée (le BoK n'a pas été lu). Version du BoK (v2.1) et dates : conflit entre sources tierces.
   - Source : IAPP store https://store.iapp.org/aigp-exam/ ; https://iapp.org/certify/aigp-candidate-handbook ; tiers https://verifywise.ai/ai-governance-library/standards-and-certifications/iapp-aigp-certification
   - Éditeur : IAPP. Confiance : moyenne-haute (prix, format) ; basse (BoK). Classe : officiel + tiers.
10. Maven « AI Evals For Engineers & PMs » (Hamel Husain, Shreya Shankar) : un « Certificate of Completion » est délivré, sans examen mentionné (six devoirs optionnels). 4 200 USD, 8 semaines à 3-5 h/semaine, 33 sessions live ; prochaine cohorte 10 oct.-21 nov. 2026, dernière de 2026. Une page tierce (beri.net) indiquait « pas de certificat » : conflit, la page Maven fait foi. Attestation de complétion, pas d'examen surveillé.
    - Source : https://maven.com/parlance-labs/evals ; exemple de certificat https://maven.com/certificate/QXtWAbqm
    - Éditeur : Maven. Confiance : moyenne-haute. Classe : officiel (vendeur du cours).
11. Reconnaissance : aucune enquête indépendante d'employeurs trouvée. Les sources convergent (faiblement) sur le fait que les certifications cloud (AWS, Google, Azure) pèsent plus que les certificats de cours ; un sondage de 200 recruteurs (83 % « départage seulement », 91 % préfèrent un portfolio) n'est pas vérifiable. Un chiffre Dice (36 % des offres tech exigent des compétences IA) est cité par InfoWorld. Rien de spécifique au conseil français.
    - Source : https://www.infoworld.com/article/4157327/are-ai-certifications-worth-the-investment.html ; https://skillsetcourse.com/market/ai-certification-worth-it-2026 ; https://letsdatascience.com/news/survey-finds-ai-certifications-gain-career-value-4b00f2fb
    - Éditeur : presse / tiers. Confiance : basse. Classe : tiers.

## Tableau

| Certification | Organisme | Part sur l'évaluation de GenAI | Format examen | Prix | Langue FR ? | Validité | Source |
|---|---|---|---|---|---|---|---|
| Generative AI Developer Professional (AIP-C01) | AWS | 11 % (domaine 5), dont LLM-as-judge, RAG, agents explicites | 75 q. (65 notées), 180 min, surveillé | 300 USD | Non vérifié | Non vérifiée | docs.aws.amazon.com (guide) |
| Generative AI Engineer Associate | Databricks | 12 % (Evaluation and Monitoring) | 45 q., 90 min, surveillé en ligne | 200 USD | Non (EN, JA, PT-BR, KO) | 2 ans | databricks.com/learn/certification |
| NCP-GENL | NVIDIA | 7 % (Evaluation) | 60-70 q., 120 min, surveillé à distance | 200 USD | Non (EN) | 2 ans | nvidia.com (page certification) |
| AI-103 Azure AI Apps and Agents Developer Associate | Microsoft | Non quantifiée, pas de domaine dédié | 120 min, surveillé (Pearson VUE) | Non vérifié | Oui | Non vérifiée | learn.microsoft.com |
| Professional ML Engineer | Google Cloud | Non explicite (pondérations non lues) | 50-60 q., 2 h, surveillé | 200 USD | Non (EN, JA) | Non vérifiée (renouvelable) | cloud.google.com |
| CT-AI v2.0 | ISTQB | Test de GenAI/LLM inclus, part non lue | 40 QCM, 60 min, 65 % | Non trouvé | Via organismes nationaux (non vérifié) ; v1.0 en non-EN jusqu'à oct. 2027 | Non vérifiée | istqb.org |
| CT-GenAI | ISTQB | Aucune (test avec GenAI) | 40 QCM, 60 min, 65 % | Non trouvé | Non vérifié | Non vérifiée | istqb.org / isqi.org |
| AIGP | IAPP | Non vérifiée (gouvernance) | 100 q., 2 h 45 | 649 / 799 USD | Non vérifié | Non vérifiée | store.iapp.org |
| AI Evals (cours) | Maven | Totale (cours dédié) | Aucun examen, certificat de complétion | 4 200 USD | Non (EN, non vérifié) | Sans objet | maven.com |

## Pistes

- Meilleur rapport « contenu d'évaluation / examen surveillé » : AWS AIP-C01 (LLM-as-judge, RAG, agents cités dans le guide), puis Databricks GenAI Engineer Associate (12 %, 200 USD, 2 ans). Ces deux examens sont toutefois centrés sur des services de l'éditeur ; aucun n'évalue la conception de jeux d'évaluation ni la validation de métriques en profondeur.
- Aucune certification surveillée ne couvre bien le fine-tuning évalué, les jeux d'évaluation et la validation de métriques. L'écart est un argument de positionnement pour EvalDojo.
- CT-AI v2.0 (testing de LLM, red teaming) est à examiner : lire le syllabus v2.0 pour mesurer la part consacrée à l'évaluation de LLM. Éviter CT-GenAI, hors sujet.
- Microsoft AI-103 est disponible en français, mais l'évaluation n'y est pas un domaine ; relire le study guide (aka.ms/AI103-StudyGuide) avant de décider.
- Lire le PDF Databricks de mars 2026 et le guide PDF Google pour les pondérations officielles.

## Cherché sans trouver

- Texte du guide PDF Databricks (illisible via WebFetch) : seuls les 12 % de la page de certification sont confirmés.
- Prix et statut de l'AI-103, validité (renouvellement annuel Microsoft non vérifié), validité et langues d'AIP-C01.
- Pondérations officielles du Google Professional ML Engineer ; Google Generative AI Leader ; AWS AI Practitioner (AIF-C01) et ML Engineer Associate : non consultés.
- NCA-GENL (associate NVIDIA) : seules des sources tierces apparaissent.
- Prix et langues de CT-AI v2.0 et CT-GenAI ; CFTL/GASQ en France ; ISO/IEC 42001 Lead Implementer/Auditor ; part « évaluation » du BoK AIGP.
- Certifications d'outils (Arize, Weights & Biases, DeepLearning.AI) : non cherchées (budget).
- Enquête indépendante sur la valeur perçue en conseil ou en France.
