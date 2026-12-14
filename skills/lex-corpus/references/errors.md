# Erreurs et quoi dire à l'utilisateur

Les outils `lex_*` passent par le connecteur Antaser. Deux sortes d'erreurs peuvent revenir.

## Erreurs de la passerelle Antaser

| Message | Sens | Que faire |
|---|---|---|
| Réservé aux abonnés actifs, abonnement non actif, formule sans accès | Le compte Antaser n'a pas droit aux outils `lex_*` | Appeler `antaser_mon_abonnement`, expliquer, ne pas réessayer |
| Quota quotidien Lex atteint | Quota de la formule Antaser épuisé pour la journée (remise à zéro à minuit UTC) | Arrêter les appels `lex_*`, répondre avec ce qui a déjà été lu et dire ce qui manque |
| Lex est indisponible / n'a pas répondu dans le délai imparti | Panne ou lenteur du service | Réessayer une fois plus tard, puis s'arrêter |
| Argument non accepté / invalide | Paramètre absent, en trop ou mal typé | Corriger d'après `tools-and-fields.md` ; ne pas renvoyer le même appel |

## Erreurs du corpus

Une erreur du corpus revient sous la forme `{"error": {"code": ..., "message": ..., "type": ...}}`. Lire `code`.

| Code | Sens | Que faire | Quoi dire |
|---|---|---|---|
| `RATE_LIMITED` | Trop de requêtes en une minute | Attendre, puis réessayer une fois | Rien, sauf si cela se reproduit |
| `QUOTA_EXCEEDED`, `QUOTA_UNAVAILABLE`, `RATE_LIMIT_UNAVAILABLE`, `SERVICE_UNAVAILABLE` | Limite ou panne temporaire du service | Réessayer une fois après une courte attente, puis s'arrêter | « Le corpus douanier est temporairement indisponible ; réessayez dans un moment. » |
| `INVALID_INPUT` | Paramètre erroné : `tec_org` absent de `lex_hs_lookup` (l'erreur liste alors `available_tec_orgs`), code avec des lettres ou du texte, `limit` hors de 1 à 50 | Corriger le paramètre ; ne pas renvoyer le même appel. Sans `tec_org`, prendre celui du pays du dossier (`CEDEAO` pour le Togo) ; si le pays est inconnu, le demander, ne jamais en supposer un | Rien |
| `NOT_FOUND` | Identifiant, article ou code absent du document | Vérifier l'identifiant (catalogue ou recherche) ; ne pas deviner les variantes une à une | Dire ce qui n'a pas été trouvé, et où |
| `NOT_A_TARIFF_LINE` | Le code est un regroupement du tarif (chapitre, position, sous-position) ou un code complété de zéros sans ligne, pas une ligne tarifaire. L'erreur donne `candidates` (lignes sous ce code, 20 au plus), `candidates_total` et `node` | Ce n'est pas un « introuvable » : relire avec le `code` d'une candidate, ou appeler `lex_hs_lookup` sur ce préfixe pour avoir toutes ses lignes et leurs taux. N'afficher aucun taux pour un regroupement | Dire quelles lignes existent sous ce code, ou demander laquelle est visée |
| `NO_RESULTS` | La recherche ne trouve rien | Reformuler une fois (autres mots, langue du document), puis s'arrêter | Dire que rien n'a été trouvé sur ce point |
| `SERVER_ERROR` | Erreur inattendue | Réessayer une fois, puis s'arrêter | Comme une indisponibilité |

Ne jamais masquer une erreur par une réponse de mémoire : si le texte n'a pas pu être lu, le dire.

## Rester dans le quota

- Planifier les appels avant le premier ; suivre `workflows.md`.
- Un appel par besoin : `lex_hs_lookup` pour un code tarifaire, `lex_get_articles_by_numbers` pour plusieurs articles.
- Ne jamais répéter un appel avec les mêmes arguments.
- Lire un catalogue une fois par domaine et le réutiliser.
- Après `NOT_FOUND` ou `NO_RESULTS`, une seule tentative corrigée. Après `NOT_A_TARIFF_LINE`, relire une des `candidates` : c'est la correction attendue.
- Nettoyer un code avant l'appel : ne garder que chiffres, points, espaces et tirets.
- Pour une demande large, annoncer le nombre d'appels et proposer un périmètre plus étroit.
