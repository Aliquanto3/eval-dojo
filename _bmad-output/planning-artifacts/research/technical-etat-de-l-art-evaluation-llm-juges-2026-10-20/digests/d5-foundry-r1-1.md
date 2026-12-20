# D5 - Azure AI Foundry : modèles disponibles comme juges (r1-1)

Recherche web du 2026-10-20 (environ 15 appels). Les dates de pages sont celles des champs `ms.date` / `updated_at` des pages Microsoft Learn.

## Constats

1. **Catalogue OpenAI "sold by Azure" : GPT-4.1, GPT-5, 5.1, 5.2, 5.4, 5.5, 5.6 et GPT-6 sont listés.** `gpt-4.1`/`-mini`/`-nano` (2025-04-14), `gpt-5`/`-mini`/`-nano` (2025-08-07), séries 5.1 à 5.6 (`gpt-5.4-mini` 2026-03-17, `gpt-5.5` 2026-04-24, `gpt-5.6-sol/terra/luna` 2026-06/07), `gpt-6-astra`, `gpt-6-sol`, `gpt-6-luna` (2026-09), `gpt-6.1-sol` (2026-09-29). Les variantes `*-chat` (gpt-5-chat, 5.1-chat, 5.2-chat, 5.3-chat) sont marquées « Retired » (13 mai ou 29 juin 2026).
   - source : « Foundry Models sold by Azure », https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure ; éditeur : Microsoft ; page : ms.date 2026-09-21, updated 2026-10-08 ; consulté 2026-10-20 ; confiance haute ; classe catalogue. (GPT-6 confirmé aussi par la page « reasoning », ms.date 2026-09-21, updated 2026-09-29.)

2. **Autres familles "sold by Azure"** : Mistral (`Mistral-Large-3` Preview, `mistral-medium-3-5` Preview, `mistral-document-ai-2512`, `mistral-ocr-4-0` Preview), Meta (`Llama-4-Maverick-17B-128E-Instruct-FP8`, `Llama-3.3-70B-Instruct`), DeepSeek (`DeepSeek-V4-Pro`, `V4-Flash`, `V3.2`), xAI/SpaceXAI Grok (`grok-4.7` GA, 4.6 et 4.3 Preview), Cohere (`Cohere-command-a`, `command-a-plus-05-2026` Preview, rerank v4), Moonshot (Kimi K2.5/K2.6/K2.7 Preview). `Mistral-Large-3` : réponse JSON, appels d'outils oui. `Llama-4-Maverick` et `Llama-3.3-70B` : pas d'appel d'outils, texte seul.
   - source : même page, volet « Other model collections » ; Microsoft ; ms.date 2026-09-21 ; consulté 2026-10-20 ; confiance haute ; classe catalogue.

3. **Claude dans Foundry : deux offres, "Hosted on Azure" et "Hosted on Anthropic infrastructure".** Modèles listés : `claude-sonnet-5-5`, `claude-sonnet-5`, `claude-opus-5-5`, `claude-opus-5-5-fast`, `claude-opus-5`, `claude-opus-4-8/4-7/4-6/4-5`, `claude-haiku-5-5`, `claude-haiku-4-5`, `claude-fable-5`/`5-1`, `claude-mythos-*` (aperçu de recherche restreint). Facturation via Azure Marketplace (catégorie « partners and community », pas « sold directly »). Abonnement payant exigé ; exclus : CSP, comptes à crédits seuls, entreprises en Corée du Sud.
   - source : « Foundry Models from partners and community », https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-from-partners ; Microsoft ; ms.date 2026-09-21, updated 2026-09-22 ; consulté 2026-10-20 ; confiance haute ; classe catalogue.

4. **Claude : une région UE (Sweden Central), en Global Standard seulement ; Data Zone Standard uniquement aux États-Unis.** Dans « Global standard / Europe », tous les Claude listés ne sont déployables qu'en `swedencentral` (aucun en France Central ni West Europe). Dans « Data Zone Standard », l'onglet Europe indique « Not available » ; seuls `haiku-5-5`, `opus-4-8`, `opus-5`, `opus-5-5(-fast)`, `sonnet-5`, `sonnet-5-5` (version 2) existent en Data Zone, régions US. Global Standard = traitement dans n'importe quelle région Azure : pas de garantie de résidence UE.
   - source : même page « partners and community », section « Region availability by deployment type » ; Microsoft ; ms.date 2026-09-21 ; consulté 2026-10-20 ; confiance haute ; classe région.

5. **Claude en Europe : pas de traitement UE garanti ; Anthropic reste sous-traitant des données.** Article InfoQ (juillet 2026) : pas de data zone européenne pour Claude ; le déploiement Suède en Global Standard peut s'exécuter ailleurs ; Anthropic demeure sous-traitant ; des garde-fous peuvent envoyer du contenu à Anthropic Trust and Safety ; la page de conformité régionale d'Anthropic liste Foundry Europe comme « Coming 2026 » ; capacité parfois soumise à formulaire. Source secondaire, à recouper.
   - source : « Claude Foundry GA Europe », https://infoq.com/news/2026/07/claude-foundry-ga-europe/ ; éditeur : InfoQ ; juillet 2026 (jour non lu) ; consulté 2026-10-20 ; confiance moyenne ; classe région.

6. **OpenAI : Data Zone Standard EU disponible pour les juges plausibles.** Data Zone Europe : `gpt-4.1`, `gpt-4.1-mini`, `gpt-5-mini` en France Central, Germany West Central, Italy North, Poland Central, Spain Central, Sweden Central, West Europe (pas North Europe, Norway East, Switzerland North). `gpt-5.4-mini` : idem plus Norway East et Switzerland North (sauf North Europe). `gpt-5.5` : les 10 régions du tableau. `gpt-5.6-sol` et `gpt-6-sol` : toutes sauf North Europe. Data Zone EU = traitement dans un État membre de l'UE. Global Standard Europe : France Central, Sweden Central, West Europe présents pour ces modèles.
   - source : « Region availability for Foundry Models sold by Azure », https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability ; Microsoft ; ms.date 2026-09-03, updated 2026-10-19 ; consulté 2026-10-20 ; confiance haute ; classe région.

7. **Mistral et Llama en UE** : `Mistral-Large-3` (Preview, sold by Azure) est en Global Standard dans les 12 régions du tableau Europe. `Mistral-large`, `mistral-medium-2505`, `Llama-4-Scout` (offre partenaires) : Global Standard dans toutes les régions UE listées ; la Data Zone des partenaires n'existe qu'aux États-Unis. Le statut Data Zone de `Mistral-Large-3` n'a pas été vérifié ligne à ligne.
   - sources : pages région et partenaires ci-dessus ; Microsoft ; sept.-oct. 2026 ; consulté 2026-10-20 ; confiance moyenne ; classe région.

8. **Évaluateurs intégrés fondés sur un LLM juge** : Groundedness, Relevance, Retrieval, Response Completeness (preview) exigent le paramètre `deployment_name` (modèle de l'utilisateur, « bring your own GPT models »), sortie 1-5, seuil par défaut 3, avec raison. Coherence, Fluency, Similarity, Intent Resolution, Task Adherence, Task Completion, Tool Call Accuracy sont aussi des juges LLM ; `Output Quality` et `Tool Use Quality` (preview) regroupent plusieurs évaluateurs en un appel ; `Rubric` (preview) note selon des critères pondérés ; graders Azure OpenAI (Model Labeler, Model Scorer) et évaluateurs personnalisés disponibles. **Groundedness Pro** (preview) passe par Azure AI Content Safety, sans déploiement de modèle, sortie booléenne. Les pages lues ne nomment aucun modèle précis obligatoire (GPT-4o, GPT-4.1...) : elles disent « GPT models ».
   - sources : « Built-in Evaluators Reference », https://learn.microsoft.com/en-us/azure/foundry/concepts/built-in-evaluators (ms.date 2026-09-09, updated 2026-10-08) ; « RAG evaluators », https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/rag-evaluators (ms.date 2026-06-02, updated 2026-08-26) ; Microsoft ; consulté 2026-10-20 ; confiance haute ; classe évaluateur.

9. **Pas de juge open dédié (Prometheus, etc.) trouvé dans le catalogue lu.** Les pages lues listent Mistral, Llama, DeepSeek, Grok, Kimi, Phi, Cohere, aucun modèle d'évaluation dédié. Absence non prouvée de façon exhaustive (catalogue complet du portail non parcouru).
   - source : pages catalogue ci-dessus ; Microsoft ; consulté 2026-10-20 ; confiance basse ; classe catalogue.

10. **Sorties structurées** : « Structured outputs » est coché pour tous les modèles reasoning OpenAI du tableau (gpt-5, 5.1, 5.2, 5.4, 5.5, 5.6, gpt-5-mini, gpt-5.4-mini, GPT-6) ; GPT-4.1/mini/nano : « Structured outputs (chat completions) ». Claude : pour `claude-sonnet-5-5` et `claude-haiku-5-5`, `output_format` n'est pris en charge qu'avec `thinking={"type":"adaptive"}` ; non pris en charge pour `claude-fable-5-1`. Mistral-Large-3 : réponses JSON ; Llama-4 et 3.3 : texte seul.
    - sources : pages « sold by Azure », « reasoning » (https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning, ms.date 2026-09-21), « partners » ; Microsoft ; consulté 2026-10-20 ; confiance haute ; classe capacité.

11. **Logprobs et température** : le tableau de fonctionnalités GPT-6 (astra, sol, luna, 6.1-sol) coche `logprobs`, `temperature`, `top_p`. Le tableau GPT-5 (5.x, 5-mini...) ne contient aucune ligne `logprobs` ni `temperature` (donc non annoncé ; non vérifié). Claude sur Foundry (sonnet-5-5, haiku-5-5, opus-5...) : `temperature` et `top_k` non pris en charge, `top_p` fixé à 0,99 : pas de température 0 contrôlable, aucun logprobs annoncé. GPT-4.1 : support des logprobs non vérifié ici.
    - sources : page « reasoning » et page « partners » ; Microsoft ; consulté 2026-10-20 ; confiance moyenne ; classe capacité.

12. **Prix `gpt-4.1-mini`** : Global Standard 0,40 $ entrée / 1,60 $ sortie par million de tokens ; Data Zone Standard EU 0,44 $ / 1,76 $. Source : agrégateur tiers, non officielle. La page officielle Azure OpenAI Pricing n'affiche pas les montants dans le rendu lu (valeurs `$-`), avec la mention « GPT-6 Sol and Luna prices are currently in processing for publishing ».
    - sources : https://www.azurespeed.com/AzureAiModelPricing/Models/openai-gpt-4-1-mini (agrégateur ; date non indiquée, tarifs effectifs 2025-04 à 2026-06) ; https://azure.microsoft.com/pricing/details/azure-openai/ (Microsoft ; sans date, montants absents) ; consulté 2026-10-20 ; confiance moyenne ; classe prix.

13. **Prix Claude Sonnet 5.5** : 2 $ entrée / 10 $ sortie par million de tokens dans Foundry, d'après la presse et un agrégateur (llmreference.com, rafraîchi 2026-09-28). Sonnet 5 : tarif promotionnel 2/10 $ jusqu'au 31 août 2026, puis 3/15 $. Aucune page officielle de prix Claude-dans-Foundry lue.
    - sources : résultats de recherche (windowsreport.com, llmreference.com, InfoQ) ; éditeurs tiers ; juillet-sept. 2026 ; consulté 2026-10-20 ; confiance basse ; classe prix.

## Tableau

« GS » = Global Standard ; « DZ EU » = Data Zone Standard UE ; « nv » = non vérifié.

| modèle | fournisseur | type de déploiement | régions UE | sorties structurées | logprobs | prix entrée/sortie ($/M tokens) | source |
|---|---|---|---|---|---|---|---|
| gpt-4.1-mini | OpenAI (sold by Azure) | GS, DZ EU | DZ EU : France C., Germany WC, Italy N., Poland C., Spain C., Sweden C., West Europe | oui (chat completions) | nv | 0,40/1,60 GS ; 0,44/1,76 DZ EU (agrégateur tiers) | region-availability ; azurespeed |
| gpt-4.1 | OpenAI | GS, DZ EU | idem gpt-4.1-mini | oui | nv | non obtenu | region-availability |
| gpt-5-mini | OpenAI | GS, DZ EU | idem gpt-4.1-mini | oui | non annoncé (ligne absente) | non obtenu | reasoning ; region-availability |
| gpt-5.4-mini | OpenAI | GS, DZ EU | DZ EU : tout sauf North Europe | oui | non annoncé | non obtenu officiellement (0,75/4,50 cité par un agrégateur non lu, basse confiance) | region-availability ; recherche |
| gpt-5.5 | OpenAI | GS, DZ EU | 10 régions, dont France C., Sweden C., West Europe | oui | non annoncé | non obtenu | region-availability |
| gpt-6-sol | OpenAI | GS, DZ EU | tout sauf North Europe | oui | oui | non obtenu (prix « en cours de publication ») | reasoning ; pricing |
| claude-sonnet-5-5 | Anthropic (Marketplace) | GS ; DZ US seulement | Sweden Central uniquement (traitement non garanti UE) | partiel (`output_format` avec thinking adaptatif) | non annoncé ; pas de température | 2/10 (source secondaire) | partners ; InfoQ |
| claude-haiku-5-5 | Anthropic (Marketplace) | GS ; DZ US | Sweden Central uniquement | partiel (idem) | non annoncé ; pas de température | non obtenu | partners |
| Mistral-Large-3 (Preview) | Mistral (sold by Azure) | GS | 12 régions du tableau Europe | JSON | nv | non obtenu | region-availability ; models-sold-directly |
| DeepSeek-V4-Flash | DeepSeek (sold by Azure) | nv | nv | texte, JSON | nv | non obtenu | models-sold-directly |
| grok-4.7 | SpaceXAI (sold by Azure) | nv | nv | texte, JSON | nv | page tarifs Grok séparée, non lue | models-sold-directly |

## Pistes

- Résidence UE défendable : OpenAI en Data Zone Standard EU (gpt-4.1-mini pour le coût ; gpt-5.4-mini ou gpt-5.5 pour la qualité). Claude n'a pas de Data Zone UE : à valider avec le juridique ou à réserver à des données non sensibles.
- Calibration d'un juge par logprobs : GPT-6 les annonce ; GPT-4.1 et GPT-5.x à tester directement sur un déploiement (documentation muette sur GPT-5.x).
- Les évaluateurs Foundry prennent un `deployment_name` libre : un juge GPT en Data Zone EU suffit pour Groundedness, Relevance, Retrieval.
- Confirmer les prix via le calculateur Azure et les pages tarifs Claude et Grok (le rendu statique n'affiche pas les montants).
- Lire « Model retirement schedule » avant de figer un juge.

## Cherché sans trouver

- Tarifs officiels Azure par million de tokens pour gpt-5-mini, gpt-5.4-mini, gpt-5.5, gpt-6, Claude, Mistral Large 3 : montants absents du rendu de la page officielle.
- Modèle précis exigé ou recommandé par les évaluateurs intégrés : non indiqué dans les pages lues.
- Juges open dédiés (Prometheus, etc.) dans le catalogue : aucune trace.
- Dates de retrait de gpt-4.1, gpt-5, gpt-5-mini : page « Model retirement schedule » non consultée.
- Limites de débit (TPM/RPM) par modèle : page quotas non consultée.
- Logprobs de GPT-4.1 et GPT-5.x, paramètre `seed` et déterminisme : non vérifiés.
- Statut Data Zone EU de Mistral-Large-3, DeepSeek, Grok, Llama « sold by Azure » : non lu ligne à ligne.
- Page officielle Microsoft ou Anthropic confirmant l'absence ou l'arrivée d'une résidence UE pour Claude : seuls InfoQ et un résultat de recherche sur la page de conformité d'Anthropic l'évoquent.
