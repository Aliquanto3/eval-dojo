# Digest d5-foundry-r2-1 — Prix, logprobs, temperature, Mistral-Large-3 dans Foundry

Consulté le 2026-10-20. Prix en USD par million de tokens (entrée / sortie).

## Constats

1. **Modèles de raisonnement : `temperature` et `logprobs` non supportés.** La doc indique : « Reasoning models other than GPT-6 Astra don't support the following parameters: `temperature`, `top_p`, `presence_penalty`, `frequency_penalty`, `logprobs`, `top_logprobs`, `logit_bias`, `max_tokens` ». Cela couvre les GPT-5.x raisonnement (gpt-5, 5-mini, 5.4, 5.5…). GPT-6 Astra est l'exception : la page ne détaille pas ce qu'elle supporte. Un juge GPT-5.x n'a donc ni temperature ni logprobs : pas de pondération par probabilités de tokens, et le déterminisme repose sur `reasoning_effort` et un schéma de sortie structuré.
   - Source : « Azure OpenAI reasoning models - GPT-6 Astra and GPT-5 - Microsoft Foundry », https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning (section « Unsupported parameters »)
   - Éditeur : Microsoft Learn · date : ms.date 2026-09-21 (mis à jour le 2026-09-29) · consulté 2026-10-20
   - Confiance : haute · Classe : doc officielle (primaire)

2. **`reasoning_effort = none` sur GPT-5.1+ (dont 5.4, 5.5) : la doc ne dit pas que temperature redevient disponible.** Elle indique seulement que `none` est accepté par gpt-5.6, 5.5, 5.4, 5.2, 5.1. La liste des paramètres non supportés ne fait aucune exception pour `none`. Non vérifié : si temperature est alors acceptée.
   - Source : même page (notes 7 et « GPT-5 and GPT-6 reasoning features »)
   - Éditeur : Microsoft Learn · 2026-09-21 · consulté 2026-10-20 · Confiance : moyenne (absence d'exception ≠ preuve) · Classe : doc officielle (primaire)

3. **Mistral-Large-3 : prix Global Standard 0,50 / 1,50 ; Data Zone Standard 0,55 / 1,65.** Treize régions UE listées en Data Zone Standard : Belgium Central, France Central, Germany North, Germany West Central, Italy North, North Europe, Norway East, Poland Central, Spain Central, Sweden Central, Switzerland North, Switzerland West, West Europe. Une autre source le donne en Global Standard dans francecentral, swedencentral, westeurope, avec une mention « 2 zones (EU, US) » (snapshot de juillet 2026).
   - Sources : « Mistral Large 3 Azure Pricing », https://www.azurespeed.com/AzureAiModelPricing/Models/mistral-ai-mistral-large-3 ; « Mistral Large 3 », https://modelavailability.com/models/mistral-ai/mistral-large-3
   - Éditeur : azurespeed.com et modelavailability.com (trackers tiers, qui reprennent les meters Azure) · date de capture non indiquée (meters effectifs du 2025-12-01 au 2026-07-01) · consulté 2026-10-20
   - Confiance : moyenne · Classe : secondaire (agrégateur de prix)
   - Le type de déploiement est « Global Standard » et « Data Zone Standard » (facturation au token). Je n'ai pas confirmé s'il passe par un endpoint « serverless » distinct dans la doc Microsoft.

4. **Prix Foundry/Azure OpenAI (Global Standard / Data Zone Standard)** :

   | Modèle | Global (entrée / sortie) | Data Zone (entrée / sortie) |
   |---|---|---|
   | gpt-4.1-mini | 0,40 / 1,60 | 0,44 / 1,76 |
   | gpt-5-mini | 0,25 / 2,00 | 0,275 / 2,20 |
   | gpt-5.4-mini | 0,75 / 4,50 (cache 0,075) | 0,825 / 4,95 en UE (0,90 / 5,40 en APAC) |
   | gpt-5.5 | 5,00 / 30,00 | 5,50 / 33,00 en UE (jusqu'à 6,00 / 36,00 ailleurs) |

   - Sources : pages azurespeed.com `/AzureAiModelPricing/Models/openai-gpt-4-1-mini`, `openai-gpt-5-mini`, `openai-gpt-5-4-mini`, `openai-gpt-5-5` (https://azurespeed.com/AzureAiModelPricing/Models/...)
   - Éditeur : azurespeed.com (tracker tiers) · date de capture non indiquée · consulté 2026-10-20
   - Confiance : moyenne (cohérent : Data Zone = Global × 1,10) · Classe : secondaire
   - Les régions UE Data Zone de gpt-5.5 : France Central, Germany West Central, North Europe, Poland Central, Spain Central, Sweden Central, West Europe. Gpt-5.4-mini : West Europe et Sweden Central au tarif bas.

5. **Page officielle de prix inutilisable en lecture automatique.** La page azure.microsoft.com/en-us/pricing/details/azure-openai/ affiche « $- » pour gpt-5.5 et gpt-5.4-mini (prix rendus côté client). Le tableau ci-dessus n'est donc pas confirmé par la source primaire.
   - Source : « Azure OpenAI pricing », https://azure.microsoft.com/en-us/pricing/details/azure-openai/ · Éditeur : Microsoft · consulté 2026-10-20 · Confiance : haute sur le fait observé · Classe : primaire (échec de lecture)

## Cherché sans trouver

- Prix officiel Microsoft, avec date, pour les quatre modèles OpenAI : la page azure.microsoft.com ne rend pas de chiffres ; l'API `prices.azure.com` a renvoyé 0 résultat avec mon filtre (non réessayé, budget). Les prix du constat 4 sont à reconfirmer dans le calculateur Azure.
- Support de `logprobs` par gpt-4.1-mini : non vérifié. C'est un modèle non-raisonnement, donc hors de la liste d'exclusion, mais aucune page lue ne l'affirme.
- Support de `temperature` pour GPT-5.x avec `reasoning_effort=none`, et paramètres exacts de GPT-6 Astra : non vérifiés.
- Statut « serverless » et région d'hébergement exacte des données de Mistral-Large-3 dans la doc Microsoft (non lue) : seulement des trackers tiers.
- Modèles Claude (Marketplace) : hors périmètre de ce brief.
