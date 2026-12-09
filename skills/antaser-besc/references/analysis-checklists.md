# Contrôles, analyse de valeur et rapports

## Sommaire

1. Contrôles d'identité et d'acheminement
2. Contrôles physiques (contenants, poids, volume)
3. Contrôles de valeur
4. Grille de gravité des anomalies
5. Contrôles documentaires
6. Modèles de réponse
7. Formulations à employer / à éviter

Toutes les comparaisons se font **entre valeurs renvoyées par Antaser** (fiche, sous-entrées, factures, connaissements, valeurs portail) ou **lues dans un PDF effectivement ouvert**. Une valeur `null` n'est pas comparée : elle est listée comme manquante.

---

## 1. Contrôles d'identité et d'acheminement

| # | Contrôle | Sources comparées | Écart typique | Lecture |
|---|---|---|---|---|
| I1 | Numéro ECTN cohérent | `ectn_number` recherche vs fiche vs `entries[].full_number` (préfixe) | suffixe de version, sous-numéros hors séquence | Information / mineur |
| I2 | BL identique | `bl_number` (PDF BESC) vs `scraped_bl_number` (portail) vs `bills_of_lading[].bl_number` / `doc_number` | master BL vs house BL ; faute de frappe ; BL absent du BESC | Majeur si trois valeurs distinctes ; mineur si différence master/house explicable |
| I3 | Navire et voyage | `vessel_name`+`voyage_number` vs `scraped_*` vs `bills_of_lading[].vessel_voyage` | voyage différent (transbordement, ré-affectation) | Majeur si le navire diffère ; mineur si seul le voyage diffère |
| I4 | Ports | `port_of_loading/discharge` vs `scraped_*` vs BL | libellés différents pour le même port (`LOME` / `Lomé, TG`) | Information si équivalent ; majeur si port réellement différent |
| I5 | Parties | `shipper`/`consignee` vs `bills_of_lading[].shipper/consignee` vs `invoices[].supplier_name/buyer_name` | intermédiaire (trader), maison mère, transitaire en `shipper` du BL | Mineur à majeur selon qu'un lien est plausible ; à documenter, jamais à qualifier de fraude |
| I6 | Sens du flux | `type` (`IMPORT`/`EXPORT`) vs ports (port de déchargement togolais en import) | export mal typé | Majeur |
| I7 | Origine | `origin_country` vs port d'embarquement vs `country_of_origin` des lignes de facture (PDF) | marchandise chinoise embarquée à Anvers (transit) | Information, à expliquer |
| I8 | Dates | `ectn_issue_date` ≤ `validation_date` ; `invoice_date` ≤ date d'embarquement (si lue) | facture postérieure à l'embarquement | Mineur (facture définitive émise après) ; à signaler |

---

## 2. Contrôles physiques

| # | Contrôle | Sources | Lecture |
|---|---|---|---|
| P1 | Format des conteneurs | chaque numéro : 4 lettres (la 4e = `U`) + 7 chiffres | Numéro invalide = erreur de saisie/extraction → mineur ; si le BL porte un autre numéro → majeur |
| P2 | Nombre de conteneurs | `shipment_details.container_count` vs `len(containers)` vs `total_entries` (FCL groupé) vs BL | Majeur si divergence non expliquée |
| P3 | Unicité | même conteneur/châssis sur deux sous-entrées | Majeur |
| P4 | Cohérence du mode | `FCL_CONTAINER` → conteneurs ; `GROUPAGE` → `packages_description`, pas de conteneur propre ; `ROULIER_RORO` → `chassis_numbers` ; `VRAC_LIQUIDE` → volume/poids sans conteneur | Mode sans les données attendues = mineur ; mode contredit par les données (conteneurs sur un RO-RO) = majeur |
| P5 | Poids | Σ `entries[].weight_tons` vs `gross_weight_tons` ; ordre de grandeur (un 20' ne dépasse pas ~28 t de charge, un 40' ~26–29 t) | Écart < 1 % : information ; 1–10 % : mineur ; > 10 % ou charge impossible : majeur |
| P6 | Volume | Σ `entries[].volume_m3` vs `volume_m3` ; un 20' ≈ 33 m³, un 40' ≈ 67 m³, un 40' HC ≈ 76 m³ | Même échelle que P5 |
| P7 | Châssis | VIN de 17 caractères sans `I`, `O`, `Q` | Information / mineur |

---

## 3. Contrôles de valeur

### Règles

- **Une seule devise par calcul.** Ne pas convertir sans taux fourni par l'utilisateur (l'indiquer alors comme hypothèse).
- Le contrôle arithmétique de référence est **indicatif** :

  `total_indicatif = fob_value + sea_freight + charges_insurance + charges_others`

  Il n'est pas une valeur en douane : celle-ci dépend de l'Incoterm, du lieu d'introduction, des ajustements réglementaires et des justificatifs.
- Selon l'**Incoterm** :
  - `EXW` / `FCA` / `FOB` : la facture ne comprend ni fret ni assurance → `invoices[].total_amount ≈ fob_value` (à un ajustement pré-embarquement près) ;
  - `CFR` / `CPT` : la facture comprend le fret → `total_amount ≈ fob_value + sea_freight` ;
  - `CIF` / `CIP` : la facture comprend fret et assurance → `total_amount ≈ fob_value + sea_freight + charges_insurance` ;
  - `DAP` / `DPU` / `DDP` : la facture comprend aussi des frais à destination → l'écart avec le total indicatif est attendu.
- `freight_payable = COLLECT` avec un fret inclus dans la facture, ou `PREPAID` avec fret absent de la facture : incohérence à signaler.

### Contrôles

| # | Contrôle | Sources | Lecture |
|---|---|---|---|
| V1 | FOB BESC vs facture | `fob_value`/`fob_currency` vs `invoices[k].total_fob` ou `subtotal`/`currency` | Écart ≤ 0,5 % : information ; ≤ 5 % : mineur ; > 5 % : majeur |
| V2 | Fret | `sea_freight` vs `invoices[k].total_freight` (si l'Incoterm le prévoit) | Même échelle |
| V3 | Assurance | `charges_insurance` vs `invoices[k].total_insurance` ; ordre de grandeur usuel 0,1–1 % de la valeur | Prime > 3 % ou nulle en CIF : mineur à majeur |
| V4 | Total facture vs Incoterm | `invoices[k].total_amount` vs composition attendue (règles ci-dessus) | Majeur si la composition contredit l'Incoterm |
| V5 | Devises | `fob_currency`, `sea_freight_currency`, `charges_currency`, `invoices[].currency`, `entries[].fob_currency` | Devises multiples : information ; devise de facture ≠ devise FOB déclarée sans conversion visible : mineur |
| V6 | Sous-entrées | Σ `entries[].fob_value` vs `fob_value` (même devise) | Échelle V1 |
| V7 | Plusieurs factures | Σ `invoices[].total_fob` vs `fob_value` ; factures identiques (mêmes numéro/montant) = doublon probable | Doublon : information ; somme incohérente : majeur |
| V8 | Plausibilité | FOB par conteneur ou par tonne manifestement hors norme pour la marchandise déclarée (`product_codes`) | Signal à vérifier, jamais une conclusion ; le formuler comme question |
| V9 | Zéros et vides | `fob_value = 0` ou `null` sur un dossier `completed` | Mineur (extraction) à majeur (déclaration) selon le PDF |

### Présentation d'un calcul

Toujours écrire la formule et les valeurs sources :

> Total indicatif (USD) = 48 200,00 (FOB) + 2 350,00 (fret) + 96,40 (assurance) + 0,00 (autres) = **50 646,40 USD** — indicatif, Incoterm CIF déclaré.

---

## 4. Grille de gravité des anomalies

| Niveau | Définition | Exemples | Formulation |
|---|---|---|---|
| **Bloquant** | Empêche d'identifier le dossier ou rend l'analyse impossible | BESC introuvable ; accès refusé ; extraction `failed` sans PDF ouvrable ; deux dossiers différents pour un même BL sans discriminant | « Analyse impossible en l'état : … » |
| **Majeur** | Contradiction entre sources sur une donnée déterminante (identité, contenants, valeur) | BL du connaissement ≠ BL du BESC ; navire différent ; FOB facture ≠ FOB BESC > 5 % ; conteneur dupliqué ; total facture contredisant l'Incoterm | « Écart majeur à vérifier : … (source A : … ; source B : …) » |
| **Mineur** | Écart explicable ou d'ampleur limitée, ou donnée manquante secondaire | Arrondis ; libellés de ports différents ; facture datée après embarquement ; format de conteneur douteux | « Point d'attention : … » |
| **Information** | Fait utile sans contradiction | Extraction partielle ; plusieurs devises ; version 2 du dossier ; conteneur déjà vu sur un autre BESC ancien | « À noter : … » |

Règles :

- Un écart devient **majeur** dès qu'il touche l'identité de l'envoi (BL, navire, conteneur) ou la valeur au-delà de 5 %.
- Une **donnée manquante** n'est pas une anomalie de conformité : la classer « information » (si non nécessaire) ou « mineur » (si nécessaire à la question), et la nommer dans « Données manquantes ».
- Ne jamais écrire « fraude », « fausse déclaration », « sous-évaluation » comme constat ; écrire « écart », « incohérence », « à vérifier auprès de … ». La qualification appartient à l'utilisateur et aux autorités.

---

## 5. Contrôles documentaires

### Pièces attendues selon le mode

| Mode | Attendu au minimum | Souvent présent |
|---|---|---|
| `FCL_CONTAINER` | `ectn_pdf`, `bill_of_lading`, `invoice` | `customs_doc` (liste de colisage, certificat d'origine) |
| `GROUPAGE` | `ectn_pdf`, `bill_of_lading` (house BL), `invoice` | liste de colisage |
| `ROULIER_RORO` | `ectn_pdf`, `bill_of_lading`, `invoice` (ou facture d'achat du véhicule) | carte grise / titre en `customs_doc` |
| `VRAC_LIQUIDE` | `ectn_pdf`, `bill_of_lading`, `invoice` | certificat de qualité/quantité |

Une pièce absente = « pièce non jointe dans Antaser », pas « pièce inexistante ».

### Contrôles

| # | Contrôle | Lecture |
|---|---|---|
| D1 | Inventaire vs compteurs : `antaser_lister_documents` vs `attachment_counts` | Divergence = information (cache) ; se fier à l'inventaire |
| D2 | Multiplicité : `par_type.invoice > 1` | Vérifier via `nom_origine`/`libelle` s'il s'agit de proforma + définitive, de factures par lot, ou d'un doublon (`checksum` identique) |
| D3 | Extraction par document : `invoices[].extraction_status`, `bills_of_lading[].extraction_status` | `failed`/`partial` : le dire ; proposer la lecture du PDF |
| D4 | Fichier suspect : `taille_octets` très faible (< 5 ko) ou très élevé | Information ; peut expliquer un échec d'extraction |
| D5 | Lecture effective : chaque affirmation sur le contenu d'un PDF est adossée à une ouverture réussie | Sinon reformuler en « d'après la fiche extraite » |

---

## 6. Modèles de réponse

### 6.1 Fiche courte (une ligne par dossier)

> **BE/TG/26/1234567** — SOTOCO (CN) → CIMTOGO (TG) · COSCO SHIPPING LIBRA 034W · SHANGHAI → LOME · FCL 2 × 40' HC · FOB 48 200,00 USD · validé le 14/08/2026 · extraction : completed · pièces : BESC, BL, 2 factures.

### 6.2 Rapport de contrôle

```
# Contrôle du BESC BE/TG/26/1234567
Source : Antaser (fiche consultée le JJ/MM/AAAA ; extraction : completed ; version 1).
Documents : inventaire de 4 pièces ; PDF lus : facture n°1 ; non lus : BL, facture n°2, BESC.

## Conclusion
[2–3 phrases : cohérence globale, principal point à vérifier, ce qui manque.]

## 1. Identité et acheminement
| Donnée | BESC (PDF) | Portail | Connaissement | Facture | Observation |
|---|---|---|---|---|---|
| BL | … | … | … | — | identique |
| Navire / voyage | … | … | … | — | … |
| Ports | … | … | … | — | … |
| Chargeur → destinataire | … | — | … | fournisseur/acheteur : … | … |

## 2. Marchandises et contenants
- Mode : FCL_CONTAINER · 2 conteneurs : TCKU1233651 (40' HC), TCKU1233666 (40' HC) — format valide, uniques.
- Poids brut : 41,20 t · volume : 132 m³ · codes SH déclarés : 8703.22.90 (…).
- [Sous-entrées si groupé : tableau n° / conteneur / poids / FOB.]

## 3. Valeurs
- FOB 48 200,00 USD · fret 2 350,00 USD · assurance 96,40 USD · autres 0,00 USD · Incoterm CIF · fret PREPAID.
- Total indicatif (USD) = … = 50 646,40 USD (indicatif).
- Facture n°1 (FACT-0042, 02/08/2026, USD) : total 50 640,00 → écart 6,40 USD (0,01 %) : information.

## 4. Anomalies
| Gravité | Constat | Sources | Contrôle proposé |
|---|---|---|---|
| Majeur | … | … | … |
| Mineur | … | … | … |

## 5. Données manquantes
- … (champ `null` dans la fiche ; présent/absent côté portail).

## 6. Contrôles recommandés
1. …
```

### 6.3 Tableau de couverture documentaire

| Type | Ordinal | Nom d'origine | Taille | Lien | Lu | Observations |
|---|---|---|---|---|---|---|

### 6.4 Réponse à un refus d'accès

> Antaser refuse l'opération : **[message `erreur` tel que renvoyé]**.
> État du compte (`antaser_mon_abonnement`) : plan *Standard annuel*, statut *expired* depuis 4 jours, période de grâce : 6 jours restants (lecture seule).
> Pour rétablir l'accès complet : https://antaser.zakarius.com/mon-abonnement. Je n'ai pas relancé l'opération.

### 6.5 Synthèse multi-dossiers

> **12 BESC** trouvés pour « CIMTOGO » (sur 12) · 9 FCL, 2 groupage, 1 RO-RO · FOB total : **412 300,00 USD** (10 dossiers) + **38 000,00 EUR** (1 dossier) · 1 dossier sans valeur (`pending_extraction`) · période : validations du 03/06/2026 au 28/08/2026.
> [tableau détaillé]

---

## 7. Formulations à employer / à éviter

| À éviter | À employer |
|---|---|
| « La facture indique … » (sans l'avoir ouverte) | « D'après la fiche extraite de la facture n°1 (Antaser), … » |
| « Le BL est faux » | « Le numéro de BL du connaissement (X) diffère de celui déclaré sur le BESC (Y) : à vérifier (master/house BL, saisie). » |
| « Valeur en douane : 50 646 USD » | « Total indicatif FOB + fret + assurance : 50 646,40 USD (Incoterm CIF déclaré) ; la valeur en douane relève d'une analyse réglementaire distincte. » |
| « Pas de fret » (pour `sea_freight = null`) | « Fret non renseigné dans la fiche (`null`). » |
| « 3 conteneurs » (compté depuis `attachment_counts`) | « 3 conteneurs listés dans `shipment_details` : … » |
| « Le document a été vérifié » (lien généré seulement) | « Lien de téléchargement fourni (valable 15 min) ; contenu non analysé. » |
| « Sous-évaluation probable » | « FOB par tonne (X USD/t) inférieur à ce que suggère la marchandise déclarée : écart à vérifier avec la facture et les références de valeur disponibles. » |
| Montants sans devise, dates ISO brutes | `48 200,00 USD`, `14/08/2026` |
