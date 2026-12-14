# Parcours types

Quatre parcours. Chacun donne les appels, dans l'ordre, et un budget. S'arrêter dès que la réponse est possible : le budget est un plafond, pas un objectif. Une question complète demande rarement plus de 4 appels.

Avant tout parcours : si l'identifiant du document et le texte ont déjà été obtenus plus tôt dans la conversation, les réutiliser.

## 1. Trouver un article d'un code des douanes

Budget : 1 à 3 appels.

1. Identifier le code. Si l'utilisateur a nommé un pays ou une communauté et que le `code_id` est inconnu, appeler `lex_get_catalog` avec `domain: "codes"` (une fois) et choisir l'entrée par `country` et `year`. S'il existe plusieurs versions, prendre la plus récente en `production` et dire laquelle.
2. Ensuite, selon ce que l'utilisateur a donné :
   - un numéro d'article : `lex_get_article` avec `numero` ;
   - plusieurs numéros : `lex_get_articles_by_numbers` ;
   - un thème : `lex_semantic_search` avec `code_id` et une requête dans la langue du code, puis `lex_get_article` (ou `lex_get_articles_by_numbers`) pour un ou deux meilleurs résultats.
3. Citer l'article (voir `citation-and-versions.md`).

Notes :
- Un extrait de recherche localise un texte ; lire l'article avant de le citer ou d'en tirer une conclusion.
- Si `homonyms` ou `ambiguous` revient, choisir par `contexte` et dire quel article a été retenu.
- Pour comparer une même règle dans deux pays, faire l'étape 2 une fois par code ; ne jamais chercher sans `code_id`.

## 2. Lire une ligne tarifaire et ses taux

Budget : 1 à 2 appels.

1. Code tarifaire ou SH donné : `lex_hs_lookup` avec `hs_code` (nettoyé : chiffres, points, espaces, tirets) et `tec_org`, toujours (communauté du pays : `CEDEAO` pour le Togo). Un appel renvoie les lignes, leurs taux, la signification de chaque taxe et la note SH.
2. Description sans code : `lex_search_tec` (avec `tec_id` s'il est connu), puis `lex_hs_lookup` sur le meilleur code.
3. Rapporter les taux tels que renvoyés, avec le nom de chaque taxe tiré des définitions. Ne calculer un montant de droits que sur demande ; pour un calcul togolais complet (régime, code additionnel, taxes nationales), utiliser `duana_calculate_duties`.

Notes :
- Si l'utilisateur ne dit pas quel tarif s'applique, demander ou annoncer l'hypothèse : les taux diffèrent entre communautés.
- Toujours passer `tec_org` : un appel sans lui est refusé. Si le pays du dossier ne dit pas quel tarif s'applique, le demander ; ne jamais en supposer un par défaut.
- Un code court (2, 4 ou 6 chiffres) renvoie plusieurs lignes : les présenter en liste, ne pas en choisir une en silence.
- Si `tec.truncated` vaut `true`, il reste des lignes : rappeler avec `offset` = `tec.next_offset` jusqu'à `next_offset` à `null`, ou, mieux, affiner le code (position à 4 ou 6 chiffres plutôt que le chapitre). Ne jamais conclure sur une page de 50 lignes comme si elle était complète.
- `lex_get_tariff_line` ou `lex_get_tec_rates` qui répond `NOT_A_TARIFF_LINE` : le code est un regroupement. Relire une des `candidates` ou passer par `lex_hs_lookup` sur ce préfixe ; aucun taux n'est affiché pour un regroupement.
- `found: false` côté tarif signifie que le code n'existe pas dans ce tarif : le dire, ne pas deviner une ligne voisine.

## 3. Classer une marchandise dans le Système harmonisé

Budget : 2 à 4 appels.

1. `lex_search_sh` avec une description de la marchandise (ce que c'est, en quoi, à quoi elle sert).
2. Lire une ou deux positions plausibles avec `lex_get_sh_position` (`sh_id` et `code` issus de la recherche). Vérifier les notes : elles incluent et excluent explicitement des marchandises.
3. Si le choix entre deux positions dépend d'une règle générale interprétative, l'appliquer ; lire son texte avec `lex_get_sh_position` (`node_id` `rgi-1` à `rgi-6`) seulement s'il faut le citer.
4. Si l'utilisateur veut aussi les droits, finir par `lex_hs_lookup` sur le code retenu.

Notes :
- Présenter le résultat comme une proposition motivée : position, note ou règle qui la fonde, alternatives écartées et pourquoi.
- Toujours dire que seule l'administration des douanes peut rendre une décision de classement contraignante.
- Si la description est trop vague (matière, usage ou présentation inconnus), poser la question avant de dépenser des appels.

## 4. Lire un instrument d'évaluation en douane

Budget : 2 appels.

1. `lex_search_valuation` avec la question (redevances, parties liées, commissions, frais de transport…).
2. Lire le meilleur instrument avec `lex_get_valuation_instrument`, en passant l'`identifier` et la `category` renvoyés par la recherche.
3. Expliquer ce que dit l'instrument et le citer par sa catégorie, son identifiant et son titre.

Notes :
- Ces instruments sont la doctrine de l'OMD sur l'Accord sur l'évaluation de l'OMC. Ils guident l'interprétation ; la règle applicable est dans le code des douanes national ou communautaire (parcours 1).
- Ils ne donnent jamais une valeur en douane : ne jamais présenter une valeur calculée comme venant du corpus.

## Économiser les appels

- Regrouper : plusieurs articles d'un même code en un appel `lex_get_articles_by_numbers`.
- Préférer `lex_hs_lookup` à la suite recherche, ligne tarifaire, taux.
- Ne pas parcourir l'arborescence (`lex_browse_code`, `lex_list_children`, `lex_browse_sh`) pour chercher un thème ; chercher. Parcourir seulement si l'utilisateur demande un plan.
- Ne pas relire un texte pour « vérifier » : le résultat obtenu est le texte publié.
- Pour une question large, annoncer le nombre d'appels et convenir du périmètre.
