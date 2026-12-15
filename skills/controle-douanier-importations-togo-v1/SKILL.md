---
name: controle-douanier-importations-togo-v1
description: >-
  Méthode de contrôle d'une importation au Togo à partir d'un dossier, d'un
  BESC, d'un BL, d'un conteneur, d'une DDU PDF ou d'un XML SYDONIA :
  reconstitue marchandises, valeurs, classements et droits, propose une
  déclaration détaillée et la confronte à la DDU de l'opérateur. À utiliser
  pour tout contrôle documentaire et tarifaire d'importation togolaise, en
  appui du skill verifier-dossier : « contrôle documentaire », « reconstituer
  la valeur CAF », « répartir fret et assurance », « déclaration proposée »,
  « confronter à la DDU », « reproduire la liquidation SYDONIA ».
metadata:
  version: "0.2.2"
  author: Antaser
---

# Contrôle douanier des importations au Togo

Produire un contrôle reproductible même lorsque le point de départ est incomplet. Séparer sans ambiguïté les faits documentaires, les calculs, les propositions, les inférences et ce qui reste à confirmer.

## Portes d'entrée

Accepter l'un ou plusieurs des éléments suivants : pièces fournies par l'utilisateur, numéro BESC/ECTN, numéro de BL, numéro de conteneur, DDU PDF, XML SYDONIA. Si seules des références logistiques sont fournies, retrouver le BESC et ses pièces avec Antaser ; lire `references/acquisition-pieces.md` avant toute recherche.

## Textes applicables : Togo

Les dossiers sont togolais : les textes applicables sont fixés, ne pas les chercher ni les deviner.

| Besoin | Document Lex | Identifiant |
|---|---|---|
| Code des douanes, partie législative | Code des douanes du Togo (2018) | `code_id: "cdn_togo_2018"` |
| Code des douanes, partie réglementaire | Code des douanes du Togo, partie réglementaire | `code_id: "cdn_togo_reglementaire"` |
| Classement tarifaire et taux de DD | Tarif extérieur commun CEDEAO (édition 2025) | `tec_id: "tec_cedeao_2025"` ; `lex_hs_lookup` avec `tec_org: "CEDEAO"` |

- Passer ces identifiants directement aux outils `lex_*`, sans lire le catalogue.
- Ces textes valent pour un dossier de destination Togo, le seul cas d'Antaser. Si les pièces montrent une autre destination (déclaration, BESC ou connaissement d'un autre pays), ne pas appliquer le TEC CEDEAO par défaut : demander à l'utilisateur, par l'outil de questions, quel tarif appliquer (les organisations admises par `tec_org` sont listées dans `available_tec_orgs` d'une erreur `INVALID_INPUT` de `lex_hs_lookup`), en recommandant d'abord de vérifier la destination.
- N'utiliser aucun autre code ni tarif : ni le TEC UEMOA, ni un code communautaire (CEDEAO, UEMOA), ni le code d'un autre pays, sauf si l'utilisateur demande expressément une comparaison.
- Si Lex répond qu'un de ces identifiants est inconnu (nouvelle édition publiée), lire une fois `lex_get_catalog` du domaine concerné, prendre l'entrée Togo ou la plus récente édition du TEC CEDEAO en `production`, et dire laquelle a été retenue.
- La nomenclature SH (`lex_search_sh`, `lex_get_sh_position`) et la doctrine d'évaluation de l'OMD (`lex_search_valuation`) restent communes.

## Invariants

- Poser toute question à l'utilisateur avec `AskUserQuestion` (options, recommandation en premier), jamais seulement en texte dans la conversation : voir la règle « Questions à l'utilisateur » du skill `verifier-dossier`.
- Ne jamais remplacer silencieusement une pièce fournie par une pièce retrouvée ; signaler les divergences.
- Appliquer le Code des douanes du Togo et le TEC CEDEAO, rien d'autre (voir « Textes applicables : Togo »).
- Fonder le classement TEC CEDEAO, les taux de DD, les unités et les métadonnées sur Lex (`lex_*`). Citer Lex, y compris lorsque le corpus est en `staging`.
- Tirer nature, quantités, poids et valeur des pièces commerciales et logistiques ; ne jamais fabriquer une information manquante.
- Répartir le fret au prorata du poids brut et l'assurance au prorata du FOB lorsque les montants réels globaux sont connus. Ne pas réutiliser la ventilation forfaitaire d'une DDU comme méthode de correction.
- Limiter une déclaration proposée à 11 articles. Regrouper seulement des lignes soumises aux mêmes conditions de liquidation, avec une désignation de portage exacte.
- Garder séparées les familles sensibles (boissons, tabacs, alcools, produits pétroliers, véhicules, savons, marchandises à accise ou à taxation spécifique).
- Ne pas présenter une proposition comme une DDU effectivement levée : sans DDU, écrire « déclaration proposée, à confronter ».
- Ne pas chiffrer un complément définitif sans DDU actuelle : donner le montant théorique de la proposition et préparer la comparaison.

## Autorité des sources

1. Lex pour le classement TEC, les lignes tarifaires, le DD, les unités, les textes des codes et la doctrine d'évaluation.
2. Textes officiels applicables à la date d'importation pour ADA, TVA, prélèvements, prohibitions et taxes nationales (via Lex quand le texte y figure).
3. Facture, déclaration d'exportation, BESC, BL, liste de colisage, certificats et fiches techniques pour les faits commerciaux et logistiques.
4. DDU (XML SYDONIA lu par `duana_parse_ddu_xml`, ou PDF) pour reproduire ce qui a été déclaré : bases, taux, arrondis et montants.
5. DUANA pour la fiscalité togolaise (régimes, codes additionnels, paramètres des taxes) et pour calculer ou simuler les droits ; une divergence ne remplace jamais la vérification Lex ou le texte applicable.
6. Antaser pour retrouver le BESC et ses documents joints.

Si une source déterminante manque, avancer jusqu'au niveau permis par les preuves, inscrire la réserve et qualifier le résultat `provisoire`, `à confirmer` ou `non calculable`.

## Routage des références

- Toujours lire `references/methodologie.md`.
- Pièces : `references/acquisition-pieces.md`.
- Piste de preuve : `references/matrice-preuves.md`.
- Classement et liquidation : `references/classement-liquidation.md`.
- Déclaration proposée : `references/declaration-proposee.md`.
- DDU XML : `references/ddu-xml.md`.
- Avant de conclure : `references/checklist.md`.

## Script

`scripts/allocate_customs_value.py` répartit exactement FOB, fret et assurance par ligne (équilibre au franc près, CSV auditable) :

```text
python scripts/allocate_customs_value.py lignes.csv --freight-xof 1250000 --insurance-xof 85000 -o repartition.csv
```

Le CSV d'entrée porte au minimum, par ligne, le poids brut et le FOB en FCFA. Sans exécution de code, faire le même calcul à la main et montrer les formules et les résidus d'arrondi.

## Résultat attendu

- inventaire des pièces et identifiants rapprochés ;
- répertoire exhaustif des produits, avec la provenance de chaque champ ;
- confrontation « code export / code DDU / code TEC proposé » (colonne DDU `Non disponible` si besoin) ;
- reconstitution FOB, fret, assurance et CAF par produit ;
- liquidation détaillée de la déclaration proposée ;
- déclaration proposée de 11 articles au plus, ou plusieurs déclarations si aucun regroupement légal ne le permet ;
- lorsqu'une DDU existe, l'écart complet entre déclaré et proposé.

Le livrable est le constat du skill `verifier-dossier` (artefact HTML par défaut). Ne clore le contrôle que lorsque chaque chiffre important est rapproché ou accompagné d'un écart expliqué ou d'une réserve.
