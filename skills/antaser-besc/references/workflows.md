# Workflows Antaser — scénarios pas à pas

Chaque scénario donne : le déclencheur, les appels dans l'ordre, les décisions à chaque étape, la forme de la réponse. Les noms d'outils sont canoniques (`antaser_*`) ; adapter le préfixe au client.

## Sommaire

1. Retrouver un BESC à partir d'un identifiant
2. Retrouver un BESC à partir d'un nom ou d'un texte
3. Dossier complet (fiche + pièces + contrôle)
4. Consulter ou analyser une pièce jointe
5. Lire toutes les pièces d'un dossier
6. BESC groupé (sous-entrées)
7. Inventaire ou synthèse pour un client, un navire, une période
8. Comparer deux BESC
9. Suivre un conteneur ou un véhicule
10. Rapprochement facture ↔ BESC ↔ connaissement
11. Expliquer un refus ou l'état de l'abonnement
12. Dossier en attente d'extraction ou en échec
13. Demande hors périmètre Antaser

---

## 1. Retrouver un BESC à partir d'un identifiant

**Déclencheur** : l'utilisateur donne un numéro ECTN (`BE/TG/26/1234567`), un BL, un conteneur, une référence souscripteur.

**Étapes**

1. Normaliser mentalement l'identifiant : retirer les espaces superflus, garder les `/`. Ne pas « corriger » un caractère ambigu sans le dire.
2. Choisir le champ :
   - numéro ECTN complet → `antaser_obtenir_besc` directement ;
   - numéro ECTN partiel ou incertain → `antaser_rechercher_besc {ectn_number}` ;
   - BL → `antaser_rechercher_besc {bl_number}` ;
   - conteneur → `antaser_rechercher_besc {container_number}`, puis `q` si vide ;
   - référence souscripteur (`TU 1030002772`) → `antaser_rechercher_besc {q: "1030002772"}`.
3. Interpréter :
   - `total = 1` → poursuivre avec ce dossier ;
   - `total = 0` → 2e essai maximum avec le champ voisin (voir tableau des échecs de `SKILL.md`), puis demander ;
   - `total > 1` → présenter jusqu'à 5 candidats avec ECTN, BL, chargeur → destinataire, navire, ports, date de validation, FOB + devise, statut d'extraction ; demander lequel, sauf si un discriminant donné par l'utilisateur tranche.
4. Si `antaser_obtenir_besc` répond « introuvable » pour un numéro qui semblait complet : relancer `antaser_rechercher_besc {ectn_number: "<7 derniers chiffres>"}` pour trouver la graphie exacte (suffixe de version, année).

**Réponse** : une ligne d'identification par dossier trouvé ; pas de fiche complète tant que l'utilisateur n'a pas demandé le détail (sauf résultat unique et demande implicite claire).

---

## 2. Retrouver un BESC à partir d'un nom ou d'un texte

**Déclencheur** : « les BESC de SOTOCO », « la cargaison sur le COSCO LIBRA », « le dossier de riz de la semaine dernière ».

**Étapes**

1. Extraire 1 à 3 mots discriminants (raison sociale sans forme juridique, nom de navire, numéro). Éviter les mots génériques (« import », « conteneur », « Lomé »).
2. `antaser_rechercher_besc {q, limit: 10}`.
3. Si `total > affiches` : le dire ; proposer un second critère (BL, navire, référence) ou un mot supplémentaire.
4. Si `total = 0` : essayer une variante orthographique ou un fragment plus court (`SOTOCO` → `SOTOC`) ; puis demander un identifiant.
5. Antaser ne filtre pas par date ni par marchandise via l'outil MCP : pour « la semaine dernière » ou « le riz », rechercher sur un critère disponible puis **filtrer soi-même** les résultats sur `validation_date`, `ingested_at`, `product_codes`, `description_of_goods` (en le disant).

**Réponse** : tableau des candidats (≤ 10) avec les discriminants ; totaux uniquement si demandés et par devise.

---

## 3. Dossier complet (fiche + pièces + contrôle)

**Déclencheur** : « analyse ce BESC », « fais-moi le point sur le dossier », « contrôle la cohérence ».

**Étapes**

1. Identifier le dossier (scénarios 1–2).
2. `antaser_obtenir_besc` → conserver la fiche entière.
3. `antaser_lister_documents` → inventaire.
4. **Sans ouvrir de PDF**, dérouler les contrôles de `analysis-checklists.md` §1–3 sur les données structurées (fiche, `entries`, `invoices`, `bills_of_lading`, `scraped_*`).
5. Si l'utilisateur a demandé une analyse **documentaire** (« vérifie la facture », « compare avec le BL »), passer au scénario 4/5 pour les pièces concernées. Sinon, proposer cette étape en fin de réponse au lieu de la faire d'office.
6. Rédiger le rapport selon le modèle « Rapport de contrôle » (`analysis-checklists.md` §6).

**Réponse** : identification + conclusion, sections thématiques, anomalies par gravité, données manquantes, provenance.

---

## 4. Consulter ou analyser une pièce jointe

**Déclencheur** : « ouvre la facture », « télécharge le BESC », « que dit le connaissement ? », « lis le document douanier ».

**Étapes**

1. Vérifier que la demande porte bien sur l'**ouverture** d'un document (et non sur sa simple existence).
2. `antaser_lister_documents` (si pas déjà fait dans la conversation) → confirmer que le type existe ; repérer les ordinaux et `nom_origine`.
3. Si plusieurs fichiers du type demandé : demander lequel **ou**, si l'utilisateur a dit « la facture » sans précision et qu'un `principal: true` existe, prendre l'ordinal 1 en annonçant qu'il y en a d'autres.
4. `antaser_telecharger_document {ectn_number, type_document, ordinal}`.
5. Selon la demande :
   - **télécharger** → remettre le lien, sa validité (15 min), le nom du fichier attendu ; rappeler qu'il est ouvrable sans identifiant ;
   - **lire/analyser** → ouvrir le lien avec l'outil de lecture du client ; si réussi, résumer en citant les éléments lus ; si échec ou outil absent, remettre le lien et dire que le contenu n'a pas été analysé.
6. Croiser ce qui a été lu avec la fiche (facture ↔ `invoices[k]`, BL ↔ `bills_of_lading[k]`) et signaler les écarts.

**Ne pas faire** : générer un lien pour répondre à « y a-t-il une facture ? » ; générer des liens pour tous les documents quand un seul est demandé ; réécrire le lien plusieurs fois.

---

## 5. Lire toutes les pièces d'un dossier

**Déclencheur** : « récupère tous les documents », « ouvre toutes les pièces jointes », « dossier documentaire complet ».

**Étapes**

1. `antaser_lister_documents` → liste ordonnée par type puis ordinal.
2. Pour chaque document : `antaser_telecharger_document {type_document, ordinal}` puis lecture. Traiter dans l'ordre `ectn_pdf` → `bill_of_lading` → `invoice` → `customs_doc`.
3. Tenir un **tableau de couverture** au fil de l'eau :

| Type | Ordinal | Nom d'origine | Lien obtenu | Lu | Observations |
|---|---|---|---|---|---|
| ectn_pdf | 1 | BESC.pdf | oui | oui | 2 pages, cohérent avec la fiche |
| invoice | 2 | FACT-0042.pdf | oui | non | lecture échouée (PDF image) |

4. Si un téléchargement échoue (`indisponible`), noter le motif et continuer avec les autres.
5. Conclure par ce qui a été lu, ce qui ne l'a pas été, et les écarts constatés.

**Volume** : au-delà de 6–8 fichiers, annoncer le nombre et proposer de prioriser (par type) avant de tout ouvrir.

---

## 6. BESC groupé (sous-entrées)

**Déclencheur** : `is_grouped = true`, ou l'utilisateur cite un sous-numéro (`…/03`), ou parle de « plusieurs conteneurs / véhicules sur un même BESC ».

**Étapes**

1. Obtenir la fiche du BESC principal (le numéro sans `/NN`) ; si l'utilisateur donne `BE/TG/25/8195692/03`, rechercher `q: "8195692"` puis ouvrir la fiche principale.
2. Lire `total_entries` et `entries[]` :
   - vérifier que `len(entries) = total_entries` ; sinon signaler que l'extraction n'a pas restitué toutes les sous-entrées ;
   - vérifier que les `sub_number` sont continus (1..N) ;
   - vérifier que chaque `container_or_chassis` est valide (ISO 6346 ou VIN 17 caractères) et **unique** dans le dossier.
3. Contrôles agrégés (mêmes devises) : Σ `entries[].fob_value` vs `fob_value` global ; Σ `weight_tons` vs `gross_weight_tons` ; Σ `volume_m3` vs `volume_m3`. Un écart d'arrondi (< 1 %) est une information ; au-delà, une anomalie mineure à majeure selon l'ampleur.
4. Croiser les conteneurs des entrées avec `shipment_details.containers` et, si un BL est extrait, avec ses conteneurs (via une lecture du PDF si nécessaire).
5. Pour une question sur une sous-entrée précise, isoler sa ligne et rappeler qu'elle appartient au BESC principal.

**Réponse** : tableau des sous-entrées (n°, conteneur/châssis, poids, volume, FOB + devise, page) puis totaux et contrôles.

---

## 7. Inventaire ou synthèse pour un client, un navire, une période

**Déclencheur** : « combien de BESC pour CIMTOGO ? », « les dossiers du navire X », « total FOB des importations de … ».

**Étapes**

1. `antaser_rechercher_besc {q: <mot distinctif>, limit: 50}`.
2. Si `total > 50` : dire que l'outil plafonne à 50 et segmenter (`q` + `bl_number` partiel, ou `q` composé « CIMTOGO LIBRA »). Ne jamais extrapoler un total à partir d'un échantillon sans le dire.
3. Filtrer localement sur la période demandée (`validation_date`, sinon `ingested_at`) et le préciser (« période appliquée sur la date de validation »).
4. Agréger **par devise** ; ne pas convertir sans taux fourni par l'utilisateur ; indiquer le nombre de dossiers dont `fob_value` est `null`.
5. Signaler les dossiers `pending_extraction`/`failed` dont les valeurs manquent.

**Réponse** : synthèse chiffrée (nombre de BESC, répartition par mode, totaux par devise, dossiers incomplets) + tableau détaillé si ≤ 20 dossiers, sinon les 20 premiers et une proposition d'export/segmentation.

---

## 8. Comparer deux BESC

**Déclencheur** : « compare BE/TG/26/A et BE/TG/26/B », « est-ce le même envoi ? », « quelle est la différence entre les deux versions ? ».

**Étapes**

1. `antaser_obtenir_besc` pour chacun.
2. Tableau à deux colonnes : parties, navire/voyage, BL, ports, mode, conteneurs, poids, volume, FOB/fret/assurance + devises, Incoterm, dates, statut d'extraction, nombre de pièces.
3. Pour deux **versions** (`previous_version_id` de l'un = `id` de l'autre, ou suffixe ` (2)`), signaler explicitement le lien de version et lister uniquement les champs modifiés.
4. Ne pas conclure « doublon » ou « fraude » : décrire les coïncidences (même BL, même conteneur, mêmes valeurs) et laisser la qualification à l'utilisateur.

---

## 9. Suivre un conteneur ou un véhicule

**Déclencheur** : un numéro ISO 6346 (`MSKU1234567`) ou un VIN (17 caractères).

**Étapes**

1. Conteneur : `antaser_rechercher_besc {container_number}` ; si `total = 0`, `antaser_rechercher_besc {q: <numéro>}` (couvre sous-entrées et connaissement).
2. Véhicule (RO-RO) : `antaser_rechercher_besc {q: <VIN>}` (les châssis sont dans `shipment_details.chassis_numbers` et `entries[].container_or_chassis`).
3. Plusieurs BESC pour un même conteneur : normal dans le temps (réutilisation du conteneur) ; anormal s'ils partagent navire et voyage → signaler.
4. Fiche du/des dossier(s) : préciser la sous-entrée concernée le cas échéant.

---

## 10. Rapprochement facture ↔ BESC ↔ connaissement

**Déclencheur** : « la facture correspond-elle au BESC ? », « vérifie les valeurs », « le BL est-il cohérent ? ».

**Étapes**

1. Fiche + inventaire.
2. Sur les données structurées :
   - `invoices[k].total_fob` (ou `subtotal`) vs `fob_value` (même devise) ;
   - `invoices[k].total_freight` vs `sea_freight` ; `total_insurance` vs `charges_insurance` ;
   - `invoices[k].total_amount` vs `FOB + fret + assurance + autres` selon l'Incoterm (CIF : le total facture inclut fret et assurance ; FOB : il ne les inclut pas) ;
   - `supplier_name`/`buyer_name` vs `shipper`/`consignee` ;
   - `bills_of_lading[k].bl_number` vs `bl_number` vs `scraped_bl_number` ; `vessel_voyage` vs `vessel_name`+`voyage_number` ; ports ; `freight_type` vs `freight_payable`.
3. Si l'utilisateur veut le détail des lignes (quantités, prix unitaires, codes SH par article) : les lignes ne sont pas dans la réponse MCP → ouvrir le PDF de facture (scénario 4) et lire.
4. Grader chaque écart (`analysis-checklists.md` §4) et proposer un contrôle (demander la facture définitive, vérifier le house BL, etc.).

---

## 11. Expliquer un refus ou l'état de l'abonnement

**Déclencheur** : réponse `erreur` liée à l'abonnement/à l'accès, ou question directe (« mon abonnement est-il actif ? », « combien de jours me restent-ils ? »).

**Étapes**

1. `antaser_mon_abonnement {}`.
2. Restituer : plan, statut, date de fin, jours restants (ou « expiré depuis N jours »), jours de grâce restants le cas échéant, permissions utiles (`besc: read`).
3. Relier à l'erreur rencontrée avec le tableau d'`errors-and-access.md` §1 ; donner le remède (renouveler sur `https://antaser.zakarius.com/mon-abonnement`, contacter l'administrateur, reconnecter l'outil).
4. Ne pas réessayer l'opération refusée « pour voir ».

---

## 12. Dossier en attente d'extraction ou en échec

**Déclencheur** : `extraction_status ∈ {pending_extraction, failed, partial_extraction}`.

**Étapes**

1. Annoncer l'état en tête de réponse.
2. `pending_extraction` : utiliser les métadonnées de recherche (`scraped_*`, valeurs, parties) ; lister ce que la fiche apportera plus tard (conteneurs détaillés, sous-entrées, factures).
3. `failed` : citer `extraction_error` (en langage clair) ; proposer d'ouvrir le PDF BESC (`ectn_pdf`) pour lecture directe si l'utilisateur le souhaite.
4. `partial_extraction` : énumérer les champs `null` importants pour la question posée ; ne pas les déduire d'autres champs sans le dire (« le port de déchargement extrait est vide ; la valeur portail indique LOME »).
5. Ne jamais qualifier un dossier incomplet d'« irrégulier » : l'incomplétude est technique.

---

## 13. Demande hors périmètre Antaser

**Déclencheur** : classement tarifaire, calcul de droits, réglementation, valeur en douane, statut douanier d'une déclaration, position d'un navire en temps réel, contenu d'un document non joint.

**Conduite**

- Fournir les **faits Antaser** pertinents (codes SH déclarés, valeurs, Incoterm, origine, parties, documents) puis dire clairement que la règle ou le calcul relève d'une autre source (outil douanier, texte réglementaire, administration).
- Si un outil douanier est disponible dans le client, l'utiliser en second temps avec les données Antaser comme entrée, en distinguant les deux sources dans la réponse.
- Ne pas inventer un taux, un texte, un statut ou une date qu'Antaser n'a pas renvoyé.
