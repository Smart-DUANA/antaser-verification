# Erreurs, accès et abonnement

## Sommaire

1. Catalogue des messages `erreur`
2. Comment l'accès est contrôlé
3. Plans d'abonnement et états
4. Filtres de données (périmètre du compte)
5. Connexion de l'outil MCP (rappels pour dépanner l'utilisateur)
6. Conduite en cas d'erreur

---

## 1. Catalogue des messages `erreur`

Les messages sont renvoyés **tels quels** dans la clé `erreur` ; ils sont rédigés pour l'utilisateur et peuvent être cités mot pour mot.

### Erreurs de paramètres (aucun appel serveur)

| Message | Cause | Remède |
|---|---|---|
| `Fournissez au moins un critère (q, bl_number, container_number ou ectn_number).` | `antaser_rechercher_besc` appelé sans critère | Demander un identifiant ou un terme |
| `type_document invalide. Valeurs possibles : ectn_pdf, invoice, bill_of_lading, customs_doc` | Type inconnu (`facture`, `bl`, `pdf`…) | Utiliser une des quatre valeurs |
| `ordinal invalide : doit être >= 1.` | `ordinal` 0 ou négatif | Reprendre l'ordinal de l'inventaire |

### Erreurs « introuvable »

| Message | Outil | Cause | Remède |
|---|---|---|---|
| `BESC BE/TG/26/1234567 introuvable.` | `antaser_obtenir_besc`, `antaser_lister_documents` | Numéro inconnu, graphie différente (suffixe ` (2)`, année), **ou dossier hors périmètre de données selon la configuration** | Recherche partielle `ectn_number` ; si toujours rien, dire que le dossier n'est pas dans Antaser pour ce compte |
| `Document '<type>' (n°<k>) indisponible pour le BESC …` + `conseil` | `antaser_telecharger_document` | Type ou ordinal inexistant ; BESC inconnu | Reprendre `antaser_lister_documents` |

Dossier absent d'Antaser : la base est alimentée depuis le portail Antaser (origine), qui n'expose que les BESC **validés depuis environ 90 jours** (fenêtre glissante) et ne liste que la **version courante** d'un numéro (rechercher par la racine `BE/TG/26/1234567`, sans suffixe ` (2)`). Un opérateur du compte peut relancer l'ingestion d'un dossier récent depuis « Tâches → Nouveau scrape → Ciblé (par numéro BESC) » ; un dossier validé il y a plus de 90 jours n'est plus récupérable depuis le portail, le dire tel quel.

### Erreurs d'abonnement et de droits (HTTP 403 traduit)

| Message | État du compte | Ce qui reste possible | Remède |
|---|---|---|---|
| `Aucun abonnement actif sur ce compte Antaser. Souscrivez un abonnement sur https://antaser.zakarius.com/mon-abonnement pour accéder aux BESC.` | Jamais abonné, ou abonnement non encore activé (paiement en attente) | `antaser_mon_abonnement` | Souscrire / attendre la validation du paiement |
| `Abonnement expiré — accès en lecture seule pendant la période de grâce. Renouvelez sur https://antaser.zakarius.com/mon-abonnement.` | Expiré, dans les 10 jours de grâce | En pratique **tous les outils de ce skill** (lecture) fonctionnent ; ce message apparaît sur des opérations d'écriture du portail | Renouveler avant la fin de la grâce |
| `Abonnement expiré, suspendu ou résilié : accès bloqué. Renouvelez ou contactez l'administrateur via https://antaser.zakarius.com/mon-abonnement.` | Expiré au-delà de la grâce, suspendu par un administrateur, ou résilié | `antaser_mon_abonnement` seulement | Renouveler ; si `suspended`, contacter l'administrateur |
| `Accès refusé : Permission … / Scope …` | Le compte n'a pas la permission `besc`/`read` (ou la clé API n'a pas le scope `read:besc`) | Selon les permissions restantes | Vérifier `permissions` dans `antaser_mon_abonnement` ; utiliser une clé personnelle créée depuis Outils IA (scope `read:besc`) |
| `Accès refusé (403) : Accès interdit à ce BESC` | Le dossier existe mais sort du **filtre de données** du compte (pays, destinataires) | Tout le reste | Ne pas insister ; le compte n'est pas habilité pour ce dossier |
| `Accès refusé (403) : <autre détail>` | Autre refus applicatif | — | Citer le détail |

### Erreurs de session et techniques

| Message | Cause | Remède |
|---|---|---|
| `Session interne invalide — reconnectez l'outil MCP.` | Le jeton d'accès du connecteur n'est plus valable (révoqué depuis Outils IA, compte désactivé, mot de passe changé) | L'utilisateur doit **se reconnecter** dans son client (Claude.ai : Paramètres → Connecteurs → Antaser → Se reconnecter ; ChatGPT : réautoriser le connecteur ; Claude Code : `claude mcp` / nouvelle clé API) |
| `Contexte MCP non initialisé` | Défaut interne du serveur | Réessayer une fois ; sinon signaler l'incident |
| `HTTP <code>` + `detail` | Erreur non traduite (500, 502, 503, 429) | 429 : attendre quelques secondes ; 5xx : réessayer une fois puis signaler |

### Erreurs à l'ouverture d'un lien (côté navigateur / outil de lecture, pas dans la clé `erreur`)

| Réponse HTTP | Détail | Sens |
|---|---|---|
| 404 | `Lien de téléchargement expiré ou invalide — redemandez le document via l'outil MCP.` | Plus de 15 minutes ou jeton altéré |
| 403 | `Compte inactif` / `Accès refusé — vérifiez votre abonnement Antaser` | Droits perdus depuis la génération |
| 404 | `Document introuvable` | Fichier supprimé ou ré-ingéré entre-temps |

### Erreurs côté client MCP (hors serveur)

- Outil absent de la liste (`antaser_*` introuvable) : le connecteur n'est pas installé ou pas activé dans la conversation. Indiquer la page `https://antaser.zakarius.com/outils-ia` (guides d'installation).
- Connecteur « déconnecté » / « erreur 400/401 » à l'ouverture du client : reconnecter le connecteur (voir §5).

---

## 2. Comment l'accès est contrôlé

Chaque appel d'outil est exécuté **au nom du compte Antaser** qui a autorisé le connecteur (OAuth) ou dont la clé API personnelle est utilisée. La chaîne de contrôle est celle du portail :

1. **Authentification** : jeton OAuth du connecteur (`amcp_…`) ou clé API personnelle (`ak_…`, scope `read:besc`, créée depuis Outils IA, jusqu'à 10 clés actives, validité 365 jours par défaut). Échec → `Session interne invalide`.
2. **Gate d'abonnement** : l'état de l'abonnement détermine si la lecture est permise (voir §3). Échec → messages « Aucun abonnement… / expiré… / bloqué… ».
3. **Permissions** : le plan accorde `besc: read` (et `search`) ; un administrateur peut ajouter des permissions manuelles (`sources: ["manual"]`). Échec → `Accès refusé : Permission …`.
4. **Filtres de données** : restriction éventuelle du périmètre par pays d'origine et/ou destinataires (voir §4). Effet : résultats de recherche réduits silencieusement, `Accès interdit à ce BESC` sur une fiche.
5. **Audit** : chaque consultation de fiche et chaque téléchargement sont journalisés au nom du compte.

Conséquence : deux utilisateurs différents peuvent obtenir des résultats différents pour la même recherche. Ne pas généraliser « Antaser n'a pas ce dossier » : dire « ce dossier n'est pas accessible depuis ce compte ».

---

## 3. Plans d'abonnement et états

### Plans

| Libellé (`plan`) | Durée | Appareils simultanés | Public |
|---|---|---|---|
| Standard mensuel | 1 mois | 1 | Tous |
| Standard annuel | 12 mois (2 mois offerts) | 1 | Tous |
| Multi-appareils mensuel | 1 mois | 3 | Équipes |
| Multi-appareils annuel | 12 mois (2 mois offerts) | 3 | Équipes |
| Standard Illimité | À vie | 1 | VIP et autorités |
| Multi-appareils Illimité | À vie | 3 | VIP et autorités |

Tous les plans donnent la lecture et la recherche BESC **illimitées** ; ils diffèrent par la durée et le nombre d'appareils. Les connecteurs MCP et les clés API personnelles ne comptent **pas** comme des appareils (la limite d'appareils concerne les sessions du portail web).

### États (`status`) et effet sur les outils

| `status` | `days_remaining` | `grace_days_remaining` | Effet sur les 5 outils |
|---|---|---|---|
| `active` | ≥ 0 | `null` | Tout fonctionne |
| `expired` (grâce en cours) | < 0 | 1–10 | Lecture possible (les outils fonctionnent) ; rappeler la fin de grâce |
| `expired` (grâce terminée) | < 0 | 0 ou `null` | Bloqué : `Abonnement expiré, suspendu ou résilié : accès bloqué…` |
| `suspended` | — | — | Bloqué ; contacter l'administrateur |
| aucun abonnement | — | — | `abonnement` = chaîne « Aucun abonnement — … » ; bloqué |

`end_date` est la date de fin de la période payée. La période de grâce dure 10 jours après `end_date` (valeur configurée côté Antaser ; s'appuyer sur `grace_days_remaining` plutôt que sur ce chiffre).

### Restituer l'abonnement

Formuler en langage utilisateur :

> Plan **Standard annuel**, actif jusqu'au 31/03/2027 (210 jours restants). Permissions : lecture des BESC.

ou

> Plan **Multi-appareils mensuel**, **expiré depuis 4 jours** (fin le 29/08/2026). Période de grâce : 6 jours restants, accès en lecture maintenu jusqu'au 08/09/2026. Renouvellement : https://antaser.zakarius.com/mon-abonnement.

Ne pas donner de prix ni de conditions commerciales : renvoyer à la page d'abonnement.

---

## 4. Filtres de données (périmètre du compte)

Un administrateur peut restreindre un compte (hors administrateurs) par :

- **pays** (`country`) : inclure ou exclure certains pays d'origine (`origin_country`) ;
- **destinataires** (`consignee`) : inclure ou exclure certains destinataires.

Effets observables :

- `antaser_rechercher_besc` ne renvoie que les dossiers du périmètre ; `total` est le total **dans le périmètre** ;
- `antaser_obtenir_besc`, `antaser_lister_documents`, `antaser_telecharger_document` sur un dossier hors périmètre → `Accès refusé (403) : Accès interdit à ce BESC` ;
- `antaser_mon_abonnement` **n'affiche pas** ces filtres.

Conduite : quand un utilisateur s'étonne de ne pas retrouver un dossier qu'il connaît, évoquer la possibilité d'un périmètre restreint et l'orienter vers son administrateur ; ne pas tenter de reconstruire l'information du dossier interdit à partir d'autres résultats.

---

## 5. Connexion de l'outil MCP (rappels pour dépanner l'utilisateur)

- Adresse du serveur : `https://antaser-mcp.zakarius.com/mcp/` (fonctionne avec ou sans `/` final).
- **Claude.ai** : Paramètres → Connecteurs → Ajouter un connecteur personnalisé → coller l'URL → Se connecter avec ses identifiants Antaser (OAuth). En cas d'erreur, supprimer et recréer le connecteur, puis « Se reconnecter ».
- **ChatGPT** : mode développeur → Connecteurs → nouveau connecteur MCP → même URL → autorisation OAuth.
- **Claude Code** : `claude mcp add --transport http antaser https://antaser-mcp.zakarius.com/mcp/ --header "X-API-Key: ak_…"` avec une clé personnelle créée sur Outils IA.
- **Autre client** : en-tête `X-API-Key: ak_…` ou OAuth 2.1 (découverte automatique).
- Page d'aide, clés API personnelles, applications connectées, et téléchargement de ce skill : `https://antaser.zakarius.com/outils-ia`.
- Révoquer l'accès d'une application : Outils IA → Applications connectées → Révoquer (le client devra se reconnecter ; les outils renverront `Session interne invalide` entre-temps).

---

## 6. Conduite en cas d'erreur

1. **Lire le message** et le classer avec le §1.
2. **Erreur de paramètre** → corriger et rappeler une fois.
3. **Introuvable** → au plus deux essais alternatifs pertinents ; ensuite, expliquer et demander.
4. **Abonnement / droits** → `antaser_mon_abonnement`, restituer l'état, donner le remède, **ne pas relancer** l'opération refusée.
5. **Périmètre (`Accès interdit à ce BESC`)** → dire que le dossier n'est pas accessible depuis ce compte ; ne rien inférer.
6. **Session** → demander la reconnexion du connecteur ; arrêter là.
7. **Technique (5xx, 429)** → un nouvel essai après une courte attente ; puis signaler l'incident sans inventer de résultat.
8. **Erreur en cours de séquence** → conserver et présenter les résultats déjà obtenus, marquer clairement l'étape échouée, ne pas simuler la suite.
9. Toujours **citer le message exact** : il contient le lien ou l'instruction attendue par l'utilisateur.
