# Glossaire

Vocabulaire utile pour lire un dossier Antaser et dialoguer avec un utilisateur du transport maritime et de la douane. Les définitions sont descriptives ; pour la portée juridique d'un terme, renvoyer aux textes applicables.

## BESC / ECTN

| Terme | Définition |
|---|---|
| **BESC** | Bordereau Électronique de Suivi des Cargaisons : document exigé pour toute cargaison maritime à destination (ou en provenance) du Togo, établi avant l'embarquement, identifiant l'envoi, les parties, le transport et les valeurs. |
| **ECTN** | Electronic Cargo Tracking Note — nom anglais du BESC. Dans Antaser, `ectn_number` = numéro de BESC. |
| **Numéro ECTN** | Format `BE/TG/AA/NNNNNNN` : `BE` (bordereau électronique), `TG` (Togo), `AA` année, puis numéro séquentiel. Suffixes possibles : `/01`, `/02`… (sous-entrées d'un BESC groupé) ; ` (2)`, ` (3)` (versions ré-émises d'un même numéro). |
| **BESC groupé** | Un BESC principal couvrant plusieurs unités (conteneurs ou véhicules), chacune décrite par une **sous-entrée** numérotée (`is_grouped`, `total_entries`, `entries[]`). |
| **Souscripteur** | Partie qui a demandé le BESC (souvent le transitaire ou le chargeur) ; `reference_souscripteur` = référence attribuée à ce souscripteur. |
| **Validation** | Étape où le BESC est validé par l'organisme émetteur ; `validation_date`. |
| **Antaser** | Plateforme qui collecte les BESC (PDF et métadonnées) d'un compte, en extrait les données structurées et les rend consultables (portail web, API, MCP). |
| **Collecte / ingestion** | Récupération d'un BESC et de ses pièces dans Antaser (`ingested_at`). |
| **Extraction** | Lecture automatique des PDF pour produire les champs structurés (`extraction_status`). |
| **Version** | Une nouvelle collecte du même numéro crée une version (`version`, `previous_version_id`). |

## Documents

| Terme | Définition |
|---|---|
| **Connaissement / Bill of Lading (BL)** | Titre de transport maritime émis par le transporteur : preuve du contrat, reçu des marchandises, titre représentatif. `bl_number` = son numéro. |
| **Master BL / House BL** | Le master BL est émis par l'armateur au transitaire (groupeur) ; le house BL est émis par le transitaire au client final. Un BESC peut porter l'un tandis que le PDF joint est l'autre → écart de BL explicable. |
| **Facture commerciale** | Document du vendeur détaillant marchandises, quantités, prix, conditions (`invoices[]`). Une **proforma** précède la vente ; la **définitive** la constate. |
| **Liste de colisage (packing list)** | Détail des colis, poids et volumes ; souvent jointe en `customs_doc`. |
| **Certificat d'origine** | Atteste l'origine des marchandises ; souvent en `customs_doc`. |
| **Document douanier** (`customs_doc`) | Catégorie fourre-tout d'Antaser pour toute pièce autre que BESC, facture et BL. |

## Transport

| Terme | Définition |
|---|---|
| **Chargeur / Shipper** | Expéditeur des marchandises (`shipper`). |
| **Destinataire / Consignee** | Réceptionnaire (`consignee`). |
| **Notify party** | Partie à prévenir à l'arrivée. |
| **Transitaire / Forwarder** | Intermédiaire organisant le transport (`forwarder`). |
| **Armateur / Carrier** | Compagnie maritime exploitant le navire. |
| **Voyage** | Identifiant de la rotation du navire (`voyage_number`, ex. `034W`). |
| **Port d'embarquement / de déchargement** | `port_of_loading` / `port_of_discharge`. Lomé (`LOME`, `TGLFW`) pour le Togo. |
| **Lieu final de livraison** | Destination après le port (pays enclavés : Burkina Faso, Niger, Mali). |
| **Fret payé / dû** | `PREPAID` : fret réglé au départ ; `COLLECT` : fret payable à destination (`freight_payable`, `freight_type`). |
| **Transbordement** | Changement de navire en cours de route ; explique un voyage/navire différent entre BESC et BL. |

## Modes d'expédition (`shipment_mode`)

| Valeur | Sens | Données typiques |
|---|---|---|
| `FCL_CONTAINER` | Full Container Load : conteneur(s) complet(s) pour un seul chargeur | `container_count`, `containers[]`, type 20'/40'/40' HC, Dry/GP, Reefer, Open Top, Flat Rack |
| `GROUPAGE` | LCL (Less than Container Load) : marchandises de plusieurs chargeurs dans un conteneur partagé | `packages_description`, volume, house BL |
| `ROULIER_RORO` | Roll-on/Roll-off : véhicules et engins roulants | `chassis_numbers` (VIN 17 caractères) |
| `VRAC_LIQUIDE` | Liquides en vrac (hydrocarbures, huiles) | volume, poids, pas de conteneur |

## Conteneurs

| Terme | Définition |
|---|---|
| **ISO 6346** | Norme des numéros de conteneurs : 3 lettres propriétaire + `U` + 6 chiffres + 1 chiffre de contrôle (`TCKU1233651`). |
| **20' / 40' / 40' HC** | Longueurs standard (6 m / 12 m) ; HC = High Cube (2,90 m de haut). Capacités approx. : 33 m³ / 67 m³ / 76 m³. |
| **Dry / GP** | Conteneur sec standard (General Purpose). |
| **Reefer** | Conteneur frigorifique. |
| **TEU / EVP** | Équivalent vingt pieds (unité de compte). |

## Valeur et Incoterms

| Terme | Définition |
|---|---|
| **FOB** (Free On Board) | Le vendeur livre à bord au port d'embarquement ; prix hors fret et assurance maritimes. `fob_value`. |
| **CFR** (Cost and Freight) | Prix incluant le fret maritime jusqu'au port de destination, hors assurance. |
| **CIF** (Cost, Insurance and Freight) | Prix incluant fret et assurance jusqu'au port de destination. |
| **EXW / FCA** | Départ usine / franco transporteur : prix hors transport principal. |
| **CPT / CIP** | Port payé (avec assurance pour CIP) jusqu'au lieu convenu, tous modes. |
| **DAP / DPU / DDP** | Rendu au lieu de destination (déchargé pour DPU ; droits acquittés pour DDP). |
| **Fret maritime** | `sea_freight`. |
| **Assurance** | `charges_insurance` ; prime usuelle de l'ordre de 0,1–1 % de la valeur. |
| **Autres charges** | `charges_others` : manutention, frais documentaires, etc. |
| **Total indicatif** | FOB + fret + assurance + autres, calculé par le skill à titre de contrôle, **différent** de la valeur en douane. |
| **Valeur en douane** | Base d'imposition déterminée selon la réglementation douanière (méthodes d'évaluation) ; hors périmètre d'Antaser. |
| **Code SH / HS** | Système harmonisé de désignation et de codification des marchandises (6 chiffres internationaux, extensions nationales). `product_codes[].hs_code`. |

## Antaser (produit)

| Terme | Définition |
|---|---|
| **Portail** | Application web `https://antaser.zakarius.com`. |
| **Outils IA** | Page du portail pour connecter Claude, ChatGPT, Claude Code (guides), gérer ses clés API personnelles et ses applications connectées, télécharger ce skill. |
| **Clé API personnelle** | Clé `ak_…` créée par l'utilisateur, scope lecture BESC, pour les clients qui n'utilisent pas OAuth. |
| **Application connectée** | Autorisation OAuth accordée à un client (Claude.ai, ChatGPT) ; révocable depuis Outils IA. |
| **Serveur MCP** | `https://antaser-mcp.zakarius.com/mcp/` — expose les cinq outils `antaser_*`. |
| **Gate d'abonnement** | Contrôle d'accès fondé sur l'état de l'abonnement (actif, grâce, expiré, suspendu). |
| **Filtre de données** | Restriction du périmètre d'un compte par pays d'origine et/ou destinataires. |
