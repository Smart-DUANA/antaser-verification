# Outils et champs Antaser — référence complète

## Sommaire

1. Format des réponses
2. `antaser_rechercher_besc`
3. `antaser_obtenir_besc`
4. `antaser_lister_documents`
5. `antaser_telecharger_document`
6. `antaser_mon_abonnement`
7. Dictionnaire des champs
8. Correspondances entre sources
9. Cas limites observés
10. Séquences d'appels types

---

## 1. Format des réponses

- Chaque outil renvoie **du texte JSON** (`json.dumps` indenté, accents conservés). Selon le client, ce texte arrive directement ou dans `structuredContent.result` / `content[0].text` d'un `CallToolResult`. Le parser avant tout raisonnement.
- Une réponse **métier** est un objet (ou une liste) sans clé `erreur`.
- Une réponse **d'erreur** est `{"erreur": "<message>"}`, parfois complétée par `"conseil"` ou `"detail"`. Certains clients marquent en plus `isError: true`. Une erreur n'est jamais une donnée exploitable : la rapporter telle quelle (le message est déjà rédigé pour l'utilisateur) et arrêter la séquence qui en dépend. Liste exhaustive dans `errors-and-access.md`.
- Les dates sont des chaînes ISO 8601 (`2026-08-14`, `2026-08-14T09:12:33.120000+00:00`). Les montants sont des nombres décimaux sans devise ; la devise est toujours dans un champ voisin (`fob_currency`, `sea_freight_currency`, `charges_currency`, `currency`).
- Les valeurs absentes sont `null` (Python `None`). `null` signifie « non renseigné / non extrait », jamais « zéro ».
- Les noms d'outils sont canoniques (`antaser_*`). Les clients peuvent les préfixer : `mcp__antaser__antaser_rechercher_besc`, `mcp__claude_ai_Antaser_BESC__antaser_rechercher_besc`, `antaser_antaser_rechercher_besc` (Codex). Toujours identifier par le suffixe.
- Chaque consultation de fiche (`antaser_obtenir_besc`) est **journalisée** côté Antaser au nom du compte (audit des consultations). Éviter les appels redondants au même dossier dans une même conversation : réutiliser la fiche déjà obtenue.

---

## 2. `antaser_rechercher_besc`

### Entrée

```json
{
  "q": "texte libre (1 à 3 mots de préférence)",
  "bl_number": "numéro de connaissement, complet ou partiel",
  "container_number": "numéro de conteneur ISO 6346, complet ou partiel",
  "ectn_number": "numéro BESC, complet ou partiel (ex. 8195692)",
  "limit": 10
}
```

- **Au moins un** des quatre critères est obligatoire ; sinon l'outil renvoie `{"erreur": "Fournissez au moins un critère (q, bl_number, container_number ou ectn_number)."}` sans appeler le serveur.
- N'envoyer que les champs utiles (omettre les autres, ne pas envoyer de chaînes vides).
- `limit` : entier, borné automatiquement à l'intervalle 1–50 (défaut 10). Il n'existe pas de pagination (`offset`) dans l'outil : pour un inventaire long, affiner les critères plutôt que d'augmenter la limite.
- Les critères se **cumulent** (ET logique).
- Toutes les correspondances sont **insensibles à la casse** et **partielles** (`%valeur%`).

### Portée de chaque critère

| Critère | Où il cherche | Remarques |
|---|---|---|
| `ectn_number` | Numéro ECTN du BESC | Partiel : `8195692` retrouve `BE/TG/25/8195692` ; un sous-numéro `…/02` est cherché dans le numéro principal, pas dans les sous-entrées — utiliser `q` pour un sous-numéro |
| `bl_number` | BL extrait du PDF BESC, BL capturé sur le portail (`scraped_bl_number`), `bl_number` et `doc_number` du connaissement PDF | Le plus robuste des identifiants de transport |
| `container_number` | Bloc `shipment_details` du BESC principal (conteneurs FCL, châssis) | **Ne couvre pas** les conteneurs des sous-entrées ni ceux listés uniquement dans le connaissement → retomber sur `q` |
| `q` | Pour **chaque mot** : numéro ECTN, chargeur, destinataire, navire, voyage, BL, référence souscripteur, `shipment_details` (conteneurs/châssis), `container_or_chassis` des sous-entrées, conteneurs du connaissement | ≤ 3 mots : correspondance textuelle mot à mot (tous les mots requis) ; > 3 mots : recherche sémantique vectorielle avec repli textuel — moins prévisible |

Conseils :

- Nom d'entreprise : un mot distinctif suffit (`SOTOCO`, `CIMTOGO`) ; éviter « SA », « SARL », « LTD ».
- Navire + voyage : `q="LIBRA 034W"` (deux mots, tous requis).
- Sous-numéro d'un BESC groupé : `q="BE/TG/25/8195692/03"` ou `q="8195692"` puis lecture des `entries` dans la fiche.
- Ne pas mettre d'opérateurs (`AND`, guillemets, `*`) : ils sont pris littéralement.

### Sortie

```json
{
  "total": 23,
  "affiches": 10,
  "resultats": [ { ...BESCSearchResult... } ]
}
```

- `total` : nombre de BESC correspondant **dans le périmètre du compte** (les filtres de données du compte s'appliquent silencieusement) ; `affiches` : nombre renvoyé (≤ `limit`). Si `total > affiches`, le signaler.
- Tri : par date d'ingestion décroissante (`ingested_at`), c'est-à-dire du dossier le plus récemment ajouté dans Antaser au plus ancien. Ce n'est pas un tri par pertinence ni par date de BESC.
- Cache court côté serveur : deux recherches identiques rapprochées renvoient la même réponse.

### Champs d'un résultat (`BESCSearchResult`)

Identité et parties : `ectn_number`, `reference_souscripteur`, `shipper`, `consignee`.

Transport : `vessel_name`, `voyage_number`, `bl_number`, `port_of_loading`, `port_of_discharge`, `origin_country`, `shipment_mode`, `incoterm`.

Valeurs : `fob_value` + `fob_currency`, `sea_freight` + `sea_freight_currency`, `charges_insurance`, `charges_others` + `charges_currency`.

Structure : `is_grouped`, `total_entries`, `shipment_details` (objet, voir §7), `containers` (liste dérivée `[{number, type}]`).

Cycle de vie : `ingested_at`, `validation_date`, `extraction_status`.

Valeurs du portail (capturées lors de la collecte, indépendantes de l'extraction PDF) : `scraped_voyage_number`, `scraped_bl_number`, `scraped_loading_port`, `scraped_discharge_port`, `scraped_vessel_name`. Quand le champ extrait correspondant est vide, la recherche **le complète automatiquement** avec la valeur `scraped_*` — c'est pourquoi la recherche peut afficher un BL ou un navire alors que la fiche détaillée les a à `null`.

Pièces : `attachment_counts` = `{ectn_pdf, invoice, bill_of_lading, customs_doc}` (entiers), et les booléens dérivés `has_besc_pdf`, `has_invoice_pdf`, `has_bl_pdf`, `has_customs_doc_pdf` (vrai si le compteur > 0). Ce sont des indicateurs de **présence de fichiers**, pas de lecture.

---

## 3. `antaser_obtenir_besc`

### Entrée

```json
{"ectn_number": "BE/TG/26/1234567"}
```

- Donner le numéro **tel qu'il est renvoyé par la recherche** (avec ses `/`, ses espaces et un éventuel suffixe de version ` (2)`). L'outil supprime les espaces de bord et convertit lui-même `/` en `_` pour l'API ; ne pas le faire à sa place.
- Le numéro doit être exact : cet outil n'est **pas** une recherche partielle. En cas de doute, passer par `antaser_rechercher_besc` avec `ectn_number`.

### Sortie : la fiche détaillée (`BESCDetailResponse`)

Elle contient tous les champs du résultat de recherche (sans le remplissage automatique par `scraped_*` — les deux jeux sont présents séparément) plus :

Identité : `id` (identifiant interne), `type` (`IMPORT` / `EXPORT`), `forwarder` (transitaire), `freight_payable` (`PREPAID` / `COLLECT`), `ectn_issue_date`, `version`, `previous_version_id`.

Physique : `volume_m3`, `gross_weight_tons`, `product_codes` = `[{hs_code, description}]`.

Extraction : `extraction_status`, `extraction_error`, `indexing_status`, `created_at`, `updated_at`.

Pièces : `attachments[]` (voir §4 pour la sémantique) avec `id, attachment_type, ordinal, is_primary, checksum, file_size, original_filename, label_text, downloaded_at, url`. `url` est un chemin **relatif à l'API interne** qui exige une authentification : il ne s'ouvre pas tel quel — utiliser `antaser_telecharger_document` pour obtenir un lien exploitable. `attachment_counts` : mêmes compteurs que la recherche.

Sous-entrées (`entries[]`, BESC groupés) : `id, sub_number, full_number, container_or_chassis, volume_m3, weight_tons, fob_value, fob_currency, page_number`. `full_number` est de la forme `BE/TG/25/8195692/01`. Liste vide pour un BESC simple.

Factures (`invoices[]`, une par PDF de facture, `ordinal` croissant) : `id, attachment_id, ordinal, invoice_number, invoice_date, supplier_name, buyer_name, currency, shipment_method, subtotal, total_fob, total_freight, total_insurance, total_amount, extraction_status, items_count`. `invoice` (singulier) = la facture principale (`ordinal` 1), ou `null`.

Connaissements (`bills_of_lading[]`, un par PDF de BL) : `id, attachment_id, ordinal, doc_number, bl_number, shipper, consignee, vessel_voyage, port_of_loading, port_of_discharge, description_of_goods, freight_type, extraction_status`. `bill_of_lading` (singulier) = le principal, ou `null`.

Lignes de facture : la fiche donne `items_count` par facture ; les lignes détaillées (`part_number, brand, description, hs_code, country_of_origin, quantity, quantity_unit, unit_price, total_price`) ne sont **pas** renvoyées par l'outil MCP. Pour les exploiter, ouvrir le PDF de facture.

### Erreurs propres

- `{"erreur": "BESC BE/TG/26/1234567 introuvable."}` → numéro inconnu **ou** graphie différente (suffixe de version, espace). Relancer une recherche partielle.
- `{"erreur": "Accès refusé (403) : Accès interdit à ce BESC"}` → le dossier existe mais est hors du périmètre de données du compte. Ne pas insister, ne rien déduire de son contenu.

---

## 4. `antaser_lister_documents`

### Entrée

```json
{"ectn_number": "BE/TG/26/1234567"}
```

### Sortie

```json
{
  "besc": "BE/TG/26/1234567",
  "total": 4,
  "par_type": {"ectn_pdf": 1, "invoice": 2, "bill_of_lading": 1},
  "documents": [
    {
      "type_document": "invoice",
      "ordinal": 2,
      "principal": false,
      "taille_octets": 184233,
      "nom_origine": "FACTURE-2026-0042.pdf",
      "libelle": "Facture 2",
      "telecharge_le": "2026-08-14T09:12:33+00:00"
    }
  ],
  "note": "Ce BESC comporte plusieurs fichiers du même type (2 × invoice) : précisez le paramètre 'ordinal' dans antaser_telecharger_document."
}
```

- `type_document` ∈ `ectn_pdf` (le BESC lui-même), `invoice`, `bill_of_lading`, `customs_doc`.
- `ordinal` : numéro d'ordre **au sein d'un type** (la facture n°2 et le BL n°1 ont chacun leur propre séquence). `principal` = `true` pour l'ordinal 1 en général.
- `nom_origine` et `libelle` sont les meilleurs indices pour choisir entre plusieurs fichiers du même type (« Facture proforma », « Packing list » rangée en `customs_doc`, etc.).
- `taille_octets` : utile pour anticiper un PDF lourd ou détecter un fichier vide/suspect (quelques centaines d'octets).
- `note` vaut `null` quand aucun type n'est en double.
- `total: 0` est possible (BESC collecté sans pièce) : le dire ; ne pas tenter de téléchargement.

Cet inventaire est la **source de vérité** pour les pièces : il prime sur `has_*`, `attachment_counts` et `attachments[]` s'ils divergent (cache).

---

## 5. `antaser_telecharger_document`

### Entrée

```json
{
  "ectn_number": "BE/TG/26/1234567",
  "type_document": "invoice",
  "ordinal": 2
}
```

- `type_document` par défaut `ectn_pdf` ; toute autre valeur que les quatre admises → `{"erreur": "type_document invalide. Valeurs possibles : ectn_pdf, invoice, bill_of_lading, customs_doc"}`.
- `ordinal` par défaut 1 ; `< 1` → `{"erreur": "ordinal invalide : doit être >= 1."}`.
- Avant d'émettre le lien, l'outil vérifie **l'existence du fichier et les droits du compte** (abonnement, permissions, filtres) sans transférer le PDF.

### Sortie

```json
{
  "besc": "BE/TG/26/1234567",
  "document": "invoice",
  "ordinal": 2,
  "lien_telechargement": "https://antaser-mcp.zakarius.com/files/<jeton>",
  "validite": "15 minutes",
  "note": "Transmettez ce lien à l'utilisateur pour ouvrir ou télécharger le PDF."
}
```

Propriétés du lien :

- **Anonyme** : aucun identifiant n'est demandé à l'ouverture — quiconque détient l'URL peut lire le PDF pendant sa validité. Le traiter comme une donnée sensible : le remettre à l'utilisateur, ne pas le coller dans des sorties partagées ou des fichiers.
- **Valable 15 minutes**, réutilisable plusieurs fois dans ce délai (pas à usage unique).
- Après expiration : réponse HTTP 404 « Lien de téléchargement expiré ou invalide — redemandez le document via l'outil MCP. » Régénérer si la demande est toujours d'actualité.
- Le fichier livré est un PDF nommé `<ECTN avec _>_<type>[_<ordinal>].pdf`, par exemple `BE_TG_26_1234567_invoice_2.pdf`.
- Si le compte perd ses droits entre-temps (abonnement expiré, compte désactivé), l'ouverture renvoie 403 même avant expiration.

### Erreurs propres

- `{"erreur": "Document 'invoice' (n°2) indisponible pour le BESC BE/TG/26/1234567.", "conseil": "Utilisez antaser_lister_documents pour voir les documents disponibles."}` → type ou ordinal inexistant pour ce BESC (ou BESC inconnu). Reprendre l'inventaire.
- Erreurs d'accès identiques aux autres outils (voir `errors-and-access.md`).

### Lire le PDF

Générer le lien ne lit rien. Pour analyser le contenu, ouvrir l'URL avec l'outil de lecture de pages web / PDF du client (Claude.ai : outil de récupération d'URL ; Claude Code : `WebFetch` ou téléchargement puis lecture ; ChatGPT : navigation). Si aucun outil de lecture n'est disponible ou si la lecture échoue, l'indiquer explicitement et ne rien résumer.

---

## 6. `antaser_mon_abonnement`

### Entrée

Objet vide `{}`.

### Sortie

```json
{
  "compte": "nom.utilisateur",
  "abonnement": {
    "plan": "Standard annuel",
    "status": "active",
    "end_date": "2027-03-31",
    "days_remaining": 210,
    "grace_days_remaining": null,
    "reference": "SUB-2026-0001"
  },
  "permissions": [
    {"resource": "besc", "actions": ["read"], "sources": ["plan"]}
  ]
}
```

- `abonnement` est soit un objet, soit la chaîne `"Aucun abonnement — souscrivez sur https://antaser.zakarius.com/mon-abonnement"`.
- `plan` : libellé du plan (voir `errors-and-access.md` §3).
- `status` : `active`, `expired`, `suspended`.
- `days_remaining` : peut être **négatif** (« expiré depuis N jours »).
- `grace_days_remaining` : renseigné seulement quand `status = expired` et que la période de grâce court encore (lecture seule).
- `permissions[]` : ressources (`besc`, `search`, `stats`, `tasks`, `users`, `api_keys`, …) avec `actions` (`read`, `write`, `delete`…) et `sources` (`plan` = dérivée de l'abonnement, `manual` = accordée par un administrateur). Pour les outils de ce skill, seul `besc`/`read` compte (la recherche en dépend aussi).
- Les **filtres de données** (restriction par pays d'origine ou destinataires) ne figurent pas dans cette sortie : ils se manifestent par des résultats de recherche réduits ou par `Accès interdit à ce BESC` sur une fiche.

---

## 7. Dictionnaire des champs

### Identification

| Champ | Sens | Notes |
|---|---|---|
| `ectn_number` | Numéro BESC/ECTN, format `BE/TG/AA/NNNNNNN` | `AA` = année ; peut porter un suffixe de version ` (2)` quand un même numéro a été ré-émis, ou un sous-numéro `/01` dans `entries.full_number` |
| `reference_souscripteur` | Référence attribuée au souscripteur (ex. `TU 1030002772`) | Utile pour regrouper les BESC d'un même client |
| `type` | `IMPORT` / `EXPORT` | Fiche uniquement |
| `version`, `previous_version_id` | Version du dossier dans Antaser | Une ré-ingestion crée une nouvelle version ; `previous_version_id` pointe vers l'ancienne |
| `id` | Identifiant interne Antaser | Ne pas le confondre avec l'ECTN ; ne pas le montrer sauf demande |

### Parties

| Champ | Sens |
|---|---|
| `shipper` | Chargeur/expéditeur (nom, souvent suivi de l'adresse) |
| `consignee` | Destinataire |
| `forwarder` | Transitaire (fiche) |
| `supplier_name` / `buyer_name` (facture) | Vendeur / acheteur sur la facture — à rapprocher de `shipper` / `consignee` (ils peuvent différer légitimement : maison mère, trader intermédiaire) |

### Transport

| Champ | Sens | Notes |
|---|---|---|
| `vessel_name`, `voyage_number` | Navire et voyage lus dans le PDF BESC | `scraped_vessel_name`, `scraped_voyage_number` = mêmes informations lues sur le portail |
| `bl_number` | Connaissement déclaré sur le BESC | `scraped_bl_number` = portail ; `bills_of_lading[].bl_number` = lu sur le PDF du BL |
| `port_of_loading`, `port_of_discharge` | Ports d'embarquement / déchargement | `scraped_loading_port`, `scraped_discharge_port` = portail |
| `origin_country` | Pays d'origine des marchandises | En majuscules français en général (`CHINE`, `INDE`) |
| `shipment_mode` | `FCL_CONTAINER`, `GROUPAGE`, `ROULIER_RORO`, `VRAC_LIQUIDE` | Détermine la structure attendue de `shipment_details` |
| `incoterm` | `FOB`, `CFR`, `CIF`, `EXW`, `DAP`… | Conditionne l'interprétation des valeurs |
| `freight_payable` | `PREPAID` / `COLLECT` | Fiche ; à rapprocher de `freight_type` du BL |
| `validation_date` | Date de validation du BESC | Recherche et fiche |
| `ectn_issue_date` | Date d'émission | Fiche |

### `shipment_details` (objet, structure selon le mode)

| Clé | Mode concerné | Sens |
|---|---|---|
| `container_count` | FCL | Nombre de conteneurs |
| `container_type` | FCL | Type dominant (`40' Dry/GP HC`, `20' Dry/GP`) |
| `container_numbers` | FCL | Liste de numéros ISO 6346 |
| `containers` | FCL | Liste `[{number, type}]` — source de la liste `containers` dérivée |
| `chassis_numbers` | RO-RO | Numéros de châssis (VIN) des véhicules |
| `packages_description` | Groupage | Description des colis (nombre, nature) |
| autres clés (volume, poids, colis) | selon extraction | Les prendre comme données brutes, sans supposer d'unité non indiquée |

Un numéro de conteneur valide compte **4 lettres** (propriétaire + catégorie `U`) **+ 7 chiffres** (`TCKU1233651`). Un numéro qui s'écarte de ce format est une anomalie de saisie ou d'extraction à signaler.

### Physique

| Champ | Sens |
|---|---|
| `gross_weight_tons` | Poids brut total en tonnes |
| `volume_m3` | Volume total en m³ |
| `product_codes[]` | Codes SH déclarés sur le BESC avec description |
| `entries[].weight_tons`, `entries[].volume_m3` | Poids/volume propres à chaque sous-entrée |

### Valeurs

| Champ | Sens | Devise |
|---|---|---|
| `fob_value` | Valeur FOB déclarée sur le BESC | `fob_currency` |
| `sea_freight` | Fret maritime | `sea_freight_currency` |
| `charges_insurance` | Prime d'assurance | `charges_currency` |
| `charges_others` | Autres frais | `charges_currency` |
| `entries[].fob_value` | FOB par sous-entrée | `entries[].fob_currency` |
| `invoices[].subtotal`, `total_fob`, `total_freight`, `total_insurance`, `total_amount` | Totaux lus sur la facture | `invoices[].currency` |

### Extraction

| Valeur de `extraction_status` | Sens | Conduite |
|---|---|---|
| `pending_extraction` | PDF collecté, extraction pas encore faite | Fiche quasi vide : s'appuyer sur la recherche (`scraped_*`) et le dire |
| `completed` | Extraction terminée | Fiche exploitable ; rester vigilant sur les valeurs improbables |
| `partial_extraction` | Certains champs n'ont pu être lus | Nommer les champs `null` importants |
| `failed` | Extraction échouée | Lire `extraction_error` ; se limiter aux métadonnées ; proposer l'ouverture du PDF |

Chaque facture et chaque connaissement ont leur **propre** `extraction_status`.

`indexing_status` concerne l'index de recherche sémantique ; sans effet sur la lecture du dossier.

### Pièces jointes

| Champ | Sens |
|---|---|
| `attachment_type` / `type_document` | `ectn_pdf`, `invoice`, `bill_of_lading`, `customs_doc` |
| `ordinal` | Rang au sein du type (1 = principal) |
| `is_primary` / `principal` | Document principal de son type |
| `file_size` / `taille_octets` | Taille en octets |
| `original_filename` / `nom_origine` | Nom du fichier tel que déposé |
| `label_text` / `libelle` | Libellé affiché sur le portail source |
| `downloaded_at` / `telecharge_le` | Date de collecte par Antaser |
| `checksum` | Empreinte du fichier (détection de doublons) |
| `url` | Chemin API interne (authentifié) — **non ouvrable directement** |

---

## 8. Correspondances entre sources

| Donnée | Recherche | Fiche BESC | Sous-entrées | Facture | Connaissement |
|---|---|---|---|---|---|
| BL | `bl_number` (rempli par `scraped_bl_number` si vide) | `bl_number` et `scraped_bl_number` séparés | — | — | `bl_number`, `doc_number` |
| Navire / voyage | `vessel_name`, `voyage_number` (+ repli scraped) | idem + `scraped_*` | — | — | `vessel_voyage` (chaîne combinée) |
| Ports | `port_of_loading/discharge` (+ repli) | idem + `scraped_*` | — | — | `port_of_loading/discharge` |
| Chargeur / destinataire | `shipper`, `consignee` | idem + `forwarder` | — | `supplier_name`, `buyer_name` | `shipper`, `consignee` |
| Conteneurs | `containers`, `shipment_details` | idem | `container_or_chassis` | — | (dans le PDF) |
| FOB | `fob_value` + devise | idem | `fob_value` par entrée | `total_fob`, `subtotal` | — |
| Fret | `sea_freight` + devise | idem + `freight_payable` | — | `total_freight` | `freight_type` |
| Assurance | `charges_insurance` | idem | — | `total_insurance` | — |
| Marchandises | — | `product_codes` | — | `items_count` (lignes dans le PDF) | `description_of_goods` |
| Poids / volume | — | `gross_weight_tons`, `volume_m3` | `weight_tons`, `volume_m3` | — | (dans le PDF) |

Quand deux sources divergent, rapporter **les deux valeurs et leur source** ; ne pas choisir silencieusement.

---

## 9. Cas limites observés

1. **Recherche riche, fiche vide** : `extraction_status = pending_extraction`. La recherche montre BL/navire/ports (portail), la fiche a ces champs à `null`. Utiliser la recherche, mentionner l'état.
2. **Suffixe de version** : `BE/TG/26/9977931 (3)`. Le passer tel quel à `antaser_obtenir_besc`. Le numéro « nu » peut renvoyer une autre version ou « introuvable ».
3. **Plusieurs factures** : `par_type.invoice = 2`. La `note` de l'inventaire l'indique ; `invoices[]` de la fiche donne les totaux de chacune ; télécharger avec `ordinal` 1 puis 2.
4. **Connaissement présent mais BL déclaré différent** : `bills_of_lading[0].bl_number ≠ bl_number`. Signal majeur à vérifier (BL master vs house BL, erreur de saisie).
5. **BESC groupé** : `is_grouped = true`, `total_entries = N`, `entries[]` de longueur N (ou moins si l'extraction est partielle — signaler l'écart). La somme des `entries[].fob_value` peut différer du `fob_value` global (arrondis, devises).
6. **Conteneur introuvable via `container_number`** : conteneur porté par une sous-entrée ou seulement par le BL → utiliser `q`.
7. **`total` grand, `affiches` = limite** : dire qu'il existe d'autres résultats ; proposer un critère supplémentaire.
8. **`attachment_counts.customs_doc` > 0** : souvent une liste de colisage, un certificat d'origine ou une déclaration ; le `nom_origine` renseigne sur la nature réelle.
9. **`fob_currency` ≠ `sea_freight_currency`** : ne pas additionner ; présenter les deux montants avec leur devise.
10. **`erreur` en plein milieu d'une séquence** (abonnement expiré entre deux appels) : arrêter, expliquer, ne pas reprendre en boucle.
11. **Champ `url` des `attachments`** : chemin API authentifié, inutilisable par l'utilisateur ; toujours passer par `antaser_telecharger_document`.
12. **Doublon de fichier** (`checksum` identique sur deux ordinaux) : signaler que les deux pièces sont probablement le même document déposé deux fois.

---

## 10. Séquences d'appels types

### A. Dossier complet à partir d'un BL

1. `antaser_rechercher_besc {bl_number: "MEDUXX123456", limit: 5}`
2. Si un seul résultat → `antaser_obtenir_besc {ectn_number: <resultats[0].ectn_number>}` ; sinon présenter et attendre.
3. `antaser_lister_documents {ectn_number}`
4. Analyse et rapport (voir `analysis-checklists.md`).

### B. Contrôle d'une facture précise

1. `antaser_obtenir_besc` (ou recherche si numéro incomplet).
2. `antaser_lister_documents` → repérer `invoice` et ses ordinaux, `nom_origine`.
3. Demande explicite confirmée → `antaser_telecharger_document {type_document: "invoice", ordinal: k}`.
4. Ouvrir le PDF via l'outil de lecture ; comparer avec `invoices[k-1]` de la fiche et avec `fob_value`.

### C. Explication d'un refus

1. La réponse contient `erreur` mentionnant abonnement/accès.
2. `antaser_mon_abonnement {}` → `plan`, `status`, `days_remaining`, `grace_days_remaining`.
3. Restituer l'état et le lien de renouvellement ; ne pas relancer l'opération refusée.

### D. Inventaire des BESC d'un client

1. `antaser_rechercher_besc {q: "<mot distinctif du client>", limit: 50}`
2. Si `total > 50` : segmenter par un second critère (`bl_number` partiel, navire) ou demander une période/un navire.
3. Tableau : ECTN, BL, navire, ports, FOB + devise, statut d'extraction ; totaux **par devise**.

### E. Lecture de toutes les pièces d'un dossier

1. `antaser_lister_documents`.
2. Pour chaque `documents[i]` : `antaser_telecharger_document {type_document, ordinal}` → lecture.
3. Tableau de couverture : type, ordinal, nom d'origine, obtenu (oui/non), lu (oui/non), observations.
