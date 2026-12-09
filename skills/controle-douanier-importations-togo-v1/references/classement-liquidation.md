# Classement, valeur et liquidation

## Lex, source du classement et des taux

Pour chaque marchandise :

| Besoin | Outil |
|---|---|
| Trouver la position SH d'une description | `lex_search_sh` |
| Lire une position, ses notes, une règle générale interprétative (`rgi-1` à `rgi-6`) | `lex_get_sh_position` |
| Passer du code SH à la ligne TEC et à ses taux, en un appel | `lex_hs_lookup` (`tec_org: "CEDEAO"`) |
| Trouver une ligne TEC d'après une description | `lex_search_tec` |
| Lire une ligne TEC ou seulement ses taux et leurs définitions | `lex_get_tariff_line`, `lex_get_tec_rates` avec `tec_id: "tec_cedeao_2025"` |
| Lire un article du code des douanes | `lex_get_article`, `lex_get_articles_by_numbers`, `lex_semantic_search` avec `code_id: "cdn_togo_2018"` (ou `"cdn_togo_reglementaire"`) |

Conserver pour la citation :

- code SH et code TEC à dix chiffres ;
- désignation et fil hiérarchique ;
- notes légales ou explicatives décisives ;
- taux structurés et définitions des taxes ;
- unité statistique ;
- identifiant du corpus (TEC CEDEAO et son édition) ;
- statut `production` ou `staging` ;
- identifiant de nœud et `content_hash` lorsqu'ils sont fournis.

Une source Lex en `staging` est citée comme telle, avec une réserve de publication ; elle n'est pas omise. Règles de citation : skill `lex-corpus`.

## DUANA, fiscalité togolaise et calcul

| Besoin | Outil |
|---|---|
| Lire une DDU XML SYDONIA | `duana_parse_ddu_xml` |
| Intitulé d'un couple de régimes (ex. `4000`) et codes additionnels admis | `duana_get_regime_info` |
| Libellé, droits liquidés et exonérés d'un code additionnel | `duana_get_code_additionnel_info` |
| Paramètres d'une taxe (DD, RS, PCS, TVA…) ; liste des taxes | `duana_get_tax_info`, `duana_list_taxes` |
| Liquider un article | `duana_calculate_duties` |
| Comparer deux liquidations (déclaré / proposé) | `duana_simulate_duties` |

Un code additionnel ou un couple de régimes renvoyé `found=false` n'est jamais valide. Le champ `source` indique si la réponse vient de la copie figée de secours (`secours=true`) : le dire.

DUANA n'embarque aucun tarif : le taux de DD vient toujours de Lex.

- `duana_calculate_duties` (régimes 40xx) exige `dd_rate`, le taux DD de la ligne Lex (`lex_hs_lookup` avec `tec_org: "CEDEAO"`, ou `lex_get_tec_rates`) exprimé en fraction (`0.05` pour 5 %, `0.2` pour 20 %). À défaut, `dd_category` (`cat_0` à `cat_4`), jamais les deux.
- `duana_simulate_duties` exige `base_dd_rate` pour la liquidation de base (ou `dd_rate` si `base_hs_code` est absent). Le taux du scénario vient de `dd_rate` ou `dd_category` ; une sous-position modifiée exige un nouveau taux.
- `DD_RATE_REQUIRED` signifie qu'un taux manque : le lire dans Lex et relancer. Ne jamais deviner un taux.
- Les liquidations DUANA sont indicatives (`calculation_kind = simulation`). Le dire dans le constat, avec la ligne et la version Lex d'où vient chaque taux de DD.

Pour le classement et le taux de DD, la décision se fonde sur Lex et les textes applicables, jamais sur la seule sortie d'un calcul. Documenter toute divergence entre le taux pris par DUANA et la ligne Lex.

## Signaux d'irrégularité

- divergence dans les six premiers chiffres entre exportation et DDU ;
- désignation DDU générique couvrant des marchandises distinctes ;
- produit facturé absent de la DDU ;
- produits de fiscalités différentes regroupés sous un seul article ;
- code résiduel utilisé alors qu'une position spécifique existe ;
- poids ou valeur DDU incompatibles avec facture, BESC ou BL ;
- fret ou assurance sans rapport avec les montants réels ;
- origine, préférence, régime ou code additionnel incohérent ;
- taxe d'accise omise ou appliquée à une famille trop large ;
- compensation apparente entre sous-paiement d'une taxe et trop-perçu d'une autre ;
- valeur répartie entre articles sans proportion avec le FOB facturé (skill `detection-glissement-valeur`).

Ces signaux déclenchent une vérification ; ils ne prouvent pas seuls une infraction.

## Valeur

Déterminer d'abord la méthode d'évaluation et l'incoterm. En cas de doute sur la valeur :

1. rapprocher facture, paiement, contrat, BESC et BL ;
2. contrôler les ajustements de l'article 8 de l'Accord sur l'évaluation et la doctrine OMD applicable (`lex_search_valuation`, `lex_get_valuation_instrument`) ;
3. contrôler la répartition entre articles (`detection-glissement-valeur`) ;
4. expliquer la méthode et ses limites.

Aucune base de valeurs de référence n'est disponible dans ce plugin : ne jamais citer ni inventer de « valeur de référence », et l'écrire dans le constat.

## Fiscalité

Ne pas figer des taux historiques. Vérifier à la date de la déclaration :

- DD et taxes exposés par la ligne Lex ;
- ADA ou accises selon la nature exacte ;
- TVA et prélèvements communautaires ;
- taxes spécifiques liées au poids, à l'unité ou au volume ;
- taxes au niveau de la déclaration ;
- régime, préférence, exonération et code additionnel.

Calculer chaque taxe sur sa base légale. Lorsque la règle d'arrondi n'est pas confirmée par le texte ou par la reproduction du XML, garder le calcul de précision et marquer l'arrondi `à confirmer`.

## Scénarios

Produire au minimum :

- `Scénario strict` : une ligne par sous-position et traitement fiscal exacts ;
- `Déclaration proposée` : regroupements autorisés, 11 articles au plus ;
- `DDU actuelle` : seulement lorsqu'une preuve de DDU existe ;
- `Écart déclaré / proposé` : seulement lorsque les deux liquidations sont comparables.

Montrer l'effet financier des regroupements, notamment pour les taxes par article, les tonnes entamées, les plafonds ou les minimums.
