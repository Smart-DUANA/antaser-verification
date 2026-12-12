---
name: antaser-besc
version: 2.0.2
description: Rechercher, consulter, contrôler et analyser les BESC/ECTN (Bordereaux Électroniques de Suivi des Cargaisons) via le serveur MCP Antaser — retrouver un dossier par numéro ECTN, BL, conteneur ou texte libre, lire la fiche détaillée (parties, navire, ports, valeurs FOB/fret/assurance, conteneurs, sous-entrées, factures, connaissements), inventorier et ouvrir les PDF joints (BESC, factures, connaissements, documents douaniers), rapprocher les données déclarées et extraites, produire un rapport de contrôle et expliquer l'état de l'abonnement Antaser. Utiliser ce skill dès qu'une demande mentionne Antaser, BESC, ECTN, un numéro BE/TG/…, un connaissement ou un conteneur à retrouver, les pièces jointes d'un BESC, un contrôle de cohérence d'une cargaison ou une analyse douanière fondée sur un dossier Antaser.
metadata:
  author: Antaser
  homepage: https://antaser.zakarius.com/outils-ia
  mcp_server: https://antaser-mcp.zakarius.com/mcp/
---

# Antaser BESC

Antaser est la base documentaire des BESC (ECTN) traités par le compte de l'utilisateur. Le serveur MCP expose **cinq outils en lecture seule** qui appellent l'API Antaser avec l'identité du compte connecté : l'abonnement, les permissions et les filtres de données du compte s'appliquent à chaque appel exactement comme sur le portail. Ce skill explique quand appeler chaque outil, comment enchaîner les appels, comment lire les champs et comment restituer un résultat fiable.

Règle d'or : **distinguer en permanence ce qu'Antaser a renvoyé, ce qui a été calculé, et ce qui est déduit.** Ne jamais compléter une donnée manquante par une supposition présentée comme un fait.

## Fichiers de référence

Lire le fichier utile avant d'agir ; ne pas tout charger d'emblée.

| Besoin | Fichier |
|---|---|
| Entrées/sorties exactes des outils, signification de chaque champ | [references/tools-and-fields.md](references/tools-and-fields.md) |
| Scénarios pas à pas (recherche, dossier complet, documents, lots, groupage, suivi) | [references/workflows.md](references/workflows.md) |
| Contrôles de cohérence, analyse de valeur, gravité des anomalies, modèles de rapport | [references/analysis-checklists.md](references/analysis-checklists.md) |
| Messages d'erreur, états d'abonnement, plans, filtres de données, remèdes | [references/errors-and-access.md](references/errors-and-access.md) |
| Vocabulaire BESC, transport maritime, Incoterms, modes d'expédition | [references/glossary.md](references/glossary.md) |

## Les cinq outils

Noms canoniques côté serveur. Certains clients ajoutent un préfixe (`mcp__antaser__antaser_rechercher_besc`, `mcp__claude_ai_Antaser_BESC__…`, `antaser_antaser_…` dans Codex) : repérer l'outil par son **suffixe `antaser_*`**, jamais par le préfixe.

| Outil | Rôle | Paramètres | Sortie principale |
|---|---|---|---|
| `antaser_rechercher_besc` | Retrouver des BESC | `q`, `bl_number`, `container_number`, `ectn_number` (au moins un), `limit` 1–50 (défaut 10) | `{total, affiches, resultats[]}` |
| `antaser_obtenir_besc` | Fiche complète d'un BESC | `ectn_number` exact | Fiche détaillée (parties, transport, valeurs, conteneurs, `entries`, `invoices`, `bills_of_lading`, `attachments`) |
| `antaser_lister_documents` | Inventaire des PDF joints | `ectn_number` | `{besc, total, par_type, documents[], note}` |
| `antaser_telecharger_document` | Lien temporaire vers un PDF | `ectn_number`, `type_document` (`ectn_pdf` \| `invoice` \| `bill_of_lading` \| `customs_doc`), `ordinal` ≥ 1 | `{lien_telechargement, validite: "15 minutes"}` |
| `antaser_mon_abonnement` | État du compte | aucun | `{compte, abonnement, permissions}` |

Toute réponse est un objet JSON ; une réponse contenant la clé **`erreur`** n'est pas une donnée métier : la rapporter et interrompre la séquence qui en dépendait (détails dans `errors-and-access.md`).

## Choisir le parcours

1. **L'utilisateur donne un numéro ECTN complet** (`BE/TG/26/1234567`, éventuellement suivi de `/01` ou d'un suffixe ` (2)`) → `antaser_obtenir_besc` directement. Si la réponse est `BESC … introuvable`, retomber sur `antaser_rechercher_besc` avec `ectn_number` (recherche partielle) pour retrouver la graphie exacte.
2. **L'utilisateur donne un BL, un conteneur, un nom (chargeur, destinataire, navire), une référence souscripteur ou un numéro partiel** → `antaser_rechercher_besc`, puis sélection, puis `antaser_obtenir_besc` sur le candidat retenu.
3. **L'utilisateur veut savoir quelles pièces existent** → `antaser_lister_documents` (référence la plus fiable ; plus complet que les compteurs de la recherche).
4. **L'utilisateur veut ouvrir, lire, analyser ou télécharger un PDF** → `antaser_telecharger_document`, uniquement sur demande explicite portant sur ce document, et après avoir vérifié qu'il existe.
5. **L'utilisateur demande son plan, ses jours restants, ou un accès vient d'être refusé** → `antaser_mon_abonnement`.

Ne pas appeler `antaser_mon_abonnement` par réflexe avant chaque recherche : l'état informatif du compte ne prédit pas le résultat d'une opération précise. Tenter l'opération, puis interpréter l'erreur réelle si elle survient.

## Rechercher efficacement

- **Choisir le champ le plus précis** : `ectn_number` pour tout ce qui ressemble à un numéro BESC (correspondance partielle : `8195692` retrouve `BE/TG/25/8195692`), `bl_number` pour un connaissement (cherché dans le BL déclaré sur le BESC, le BL capturé du portail et le PDF de connaissement), `container_number` pour un conteneur ISO 6346 (`TCKU1233651`), `q` pour le reste.
- **`q` fonctionne mot à mot** : chaque mot doit apparaître dans au moins un champ (numéro ECTN, chargeur, destinataire, navire, voyage, BL, référence souscripteur, conteneurs et châssis du BESC et de ses sous-entrées, conteneurs du connaissement). Jusqu'à 3 mots : correspondance textuelle stricte ; au-delà, recherche sémantique — préférer donc **1 à 3 mots discriminants** (`COSCO LIBRA`, `SOTOCO`, `TCKU1233651`) plutôt qu'une phrase.
- **Conteneur d'un BESC groupé** : `container_number` ne fouille que le bloc conteneurs du BESC principal ; si rien ne sort, relancer avec `q=<numéro de conteneur>` qui couvre aussi les sous-entrées et le connaissement.
- **Combiner** deux critères (`q` + `bl_number`, par exemple) réduit le bruit ; ils se cumulent (ET).
- **Limiter** à 5–10 résultats en première intention ; monter jusqu'à 50 seulement pour un inventaire demandé. `total` indique le nombre réel de correspondances, `affiches` le nombre renvoyé : si `total > affiches`, le dire et proposer d'affiner.
- **Tri par défaut** : du plus récemment ingéré au plus ancien. Ne pas présenter le premier résultat comme « le plus pertinent ».
- **Ne jamais lancer une recherche sans critère** ; demander un identifiant ou un terme exploitable.
- **Présenter les candidats** avec les discriminants utiles : ECTN, BL, chargeur, destinataire, navire/voyage, ports, date de validation, FOB + devise, mode d'expédition, statut d'extraction. Ne sélectionner seul que si le résultat est unique ou si l'utilisateur a demandé une sélection automatique (annoncer alors le critère).

## Lire un dossier

Après sélection, appeler `antaser_obtenir_besc` avec le numéro **exact** renvoyé par la recherche (conserver `/`, espaces et suffixe de version tel que ` (3)` ; l'encodage interne des `/` est géré par l'outil, ne pas remplacer soi-même par `_`).

Garder trois couches séparées et nommées dans le raisonnement :

1. **Métadonnées de recherche** (`resultats[]`) — déjà enrichies par les champs `scraped_*` capturés sur le portail BESC ;
2. **Fiche détaillée** (`antaser_obtenir_besc`) — extraction structurée des PDF, plus `entries`, `invoices`, `bills_of_lading`, `attachments` ;
3. **Contenu des PDF réellement ouverts** — seulement si un lien a été généré **et** que le document a été lu avec une capacité de lecture disponible.

Points d'attention systématiques :

- `extraction_status` : `completed` (fiche fiable), `partial_extraction` (certains champs manquent), `pending_extraction` (fiche presque vide, s'appuyer sur la recherche et le dire), `failed` (voir `extraction_error`). Ne jamais transformer un `null` en `0` ni en « absent ».
- `scraped_*` (BL, navire, voyage, ports) = valeurs du portail ; champs homonymes sans préfixe = valeurs lues dans le PDF. Un écart entre les deux est **un signal à vérifier**, pas une fraude.
- `is_grouped` / `total_entries` / `entries[]` : un BESC groupé porte des sous-numéros `/01`, `/02`… chacun avec son conteneur ou châssis, son poids et sa valeur ; l'analyse doit se faire par sous-entrée et au total.
- `shipment_mode` (`FCL_CONTAINER`, `GROUPAGE`, `ROULIER_RORO`, `VRAC_LIQUIDE`) détermine quelles clés de `shipment_details` sont pertinentes (conteneurs, colis, châssis, volume).
- `attachment_counts` et `has_*` indiquent la **présence** de fichiers, jamais leur lecture.
- `invoices[]` / `bills_of_lading[]` peuvent contenir plusieurs entrées (une par PDF, `ordinal` croissant) ; `invoice` / `bill_of_lading` (singulier) sont les raccourcis vers le document principal.
- `version` / `previous_version_id` : le dossier a pu être ré-ingéré ; travailler sur la version consultée et le mentionner.

## Manipuler les pièces jointes

1. **Inventorier d'abord** avec `antaser_lister_documents` : chaque fichier a un `type_document`, un `ordinal` (1 = principal), un `nom_origine`, une taille. La `note` signale explicitement les types présents en plusieurs exemplaires.
2. **Générer un lien seulement sur demande explicite** d'ouverture, lecture, analyse ou téléchargement du document concerné. « Y a-t-il une facture ? » se répond avec l'inventaire, pas avec un lien.
3. **Cibler avec `ordinal`** quand un type existe en plusieurs exemplaires ; sans `ordinal`, l'outil renvoie le document principal (1).
4. **Le lien** : anonyme (quiconque le possède peut ouvrir le PDF), valable 15 minutes, réutilisable pendant cette durée, nom de fichier livré `BE_TG_26_1234567_invoice_2.pdf`. Le transmettre une fois, sans le répéter inutilement, en rappelant sa durée.
5. **Lire réellement** le PDF (outil de lecture d'URL/PDF du client) avant d'en résumer le contenu. Sans capacité de lecture, remettre le lien et dire clairement que le contenu n'a pas été analysé.
6. **Ne jamais affirmer qu'un document a été lu** sur la foi d'un `has_*`, d'un compteur, d'un checksum, d'un `url` de la fiche ou d'un lien généré.
7. Pour « tous les documents », traiter chaque fichier de l'inventaire (type + ordinal) et rendre un **tableau de couverture** : fichier, obtenu ou non, lu ou non, motif.

## Analyser et contrôler

Utiliser `analysis-checklists.md` pour le détail. Principes minimaux :

- **Identité** : ECTN, BL, navire/voyage, chargeur, destinataire, transitaire concordent entre recherche, fiche, sous-entrées, factures et connaissements.
- **Physique** : conteneurs/châssis/colis, poids brut, volume, nombre de sous-entrées concordent entre BESC, entrées et BL ; les numéros de conteneurs sont valides (4 lettres + 7 chiffres).
- **Valeur** : n'additionner que des montants de même devise. Contrôle arithmétique indicatif `FOB + fret + assurance + autres charges`, à confronter à l'Incoterm et aux totaux de facture (`total_fob`, `total_freight`, `total_insurance`, `total_amount`). Ne pas qualifier de « valeur en douane » sans analyse réglementaire distincte.
- **Documents** : nombre et types attendus selon le mode d'expédition ; factures et BL extraits (`extraction_status` de chaque document).
- **Gravité** : classer chaque écart *bloquant / majeur / mineur / information* avec la règle de gravité du fichier de référence, et proposer un contrôle concret pour chacun.

Pour le classement tarifaire, la valeur en douane ou la réglementation, Antaser fournit les faits du dossier de transport ; s'appuyer sur les sources et outils douaniers appropriés pour la règle, et le dire.

## Rédiger la réponse

- Ouvrir par l'**identification** (ECTN, chargeur → destinataire, navire, statut d'extraction) et la **conclusion principale** en une à trois phrases.
- Puis, selon la demande : acheminement ; marchandises et contenants ; analyse financière ; rapprochement des pièces ; anomalies par gravité ; données manquantes et contrôles recommandés.
- Tableaux pour comparer plusieurs BESC ou plusieurs sources d'une même donnée ; listes courtes ailleurs.
- Citer la provenance : « Antaser, BESC BE/TG/…, consulté le JJ/MM/AAAA ; statut d'extraction : … ».
- Montants avec devise et séparateurs lisibles ; dates au format JJ/MM/AAAA ; noms d'entreprises tels que renvoyés.
- **Sobriété sur les données personnelles** : adresses complètes, téléphones et contacts ne sont repris que s'ils servent l'analyse demandée.
- Ne jamais inventer de référence réglementaire, de tarif, de taux ou de document.

## Gérer les échecs

| Situation | Conduite |
|---|---|
| `total: 0` | Vérifier espaces, tirets, `O`/`0`, préfixes ; essayer le champ voisin (`ectn_number` partiel, `q` au lieu de `container_number`) ; ne pas boucler au-delà de 2–3 essais pertinents |
| Trop de résultats | Ajouter un critère, ou présenter les 5 premiers avec discriminants et demander |
| `erreur` liée à l'abonnement | Appeler `antaser_mon_abonnement`, expliquer l'état, orienter vers `https://antaser.zakarius.com/mon-abonnement`, ne pas contourner |
| `Accès refusé (403) : Accès interdit à ce BESC` | Le dossier existe mais sort du périmètre de données du compte (pays/destinataires) : le dire sans révéler son contenu |
| `pending_extraction` | Exploiter la recherche, lister ce qui manque, ne rien deviner |
| Document `indisponible` | Reprendre l'inventaire ; corriger type ou ordinal ; sinon indiquer la pièce manquante |
| Lien expiré (« Lien de téléchargement expiré ou invalide ») | Régénérer seulement si la demande explicite est toujours d'actualité |
| `Session interne invalide` | Demander à l'utilisateur de reconnecter l'outil MCP (Outils IA → se reconnecter) |

## Vérifications finales

Avant d'envoyer, confirmer que :

- chaque donnée importante est rattachée à sa source (recherche, fiche, sous-entrée, facture n°X, BL n°X, PDF lu) ;
- aucune addition ne mélange des devises ;
- aucun `null` n'est devenu un zéro ou une absence ;
- les écarts sont présentés comme signaux à vérifier avec un contrôle proposé ;
- les documents non obtenus ou non lus sont nommés ;
- les limites d'accès, de filtre ou d'extraction sont visibles dans la conclusion ;
- les liens de téléchargement remis sont accompagnés de leur durée de validité.
