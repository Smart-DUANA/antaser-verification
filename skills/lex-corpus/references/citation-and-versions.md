# Citation et versions

## Contenu d'une citation

Chaque affirmation juridique porte, à côté ou dans une courte liste de sources finale :

1. **Le document** : son titre tel que renvoyé par `lex_get_catalog` (à défaut, son identifiant), avec le pays ou la communauté.
2. **La disposition** : numéro d'article pour un code des douanes ; code tarifaire pour une ligne ; code de position pour le Système harmonisé ; catégorie et identifiant pour un instrument d'évaluation.
3. **La version du document** : `year` pour un code des douanes, `edition_year` pour un tarif, `version` pour le Système harmonisé, tirés de l'entrée du catalogue.
4. **Le statut**, seulement s'il vaut `staging` : dire que le document n'est pas encore validé pour publication.

Exemples de forme (contenu illustratif) :

- Code des douanes : « Code des douanes du Togo (2018), article 20 bis. »
- Tarif : « Tarif extérieur commun de la CEDEAO (édition 2022), ligne 0101.21.00.00. »
- Système harmonisé : « Système harmonisé 2022, position 01.01, note explicative. »
- Évaluation : « Avis consultatif 1.1 de l'OMD. »

Garder `content_hash` hors du texte, sauf si l'utilisateur demande une référence vérifiable ; le donner alors exactement tel que renvoyé. Pour un tarif ou le SH, si `content_hash` vaut `null`, citer la version par `document_checksum`.

## Règles

- **Pas de source, pas d'affirmation.** Ce qui n'a pas été lu dans un résultat d'outil de la conversation n'est pas présenté comme le droit. Des connaissances générales peuvent être ajoutées seulement si elles sont clairement présentées comme telles et séparées du texte cité.
- **Citer, puis expliquer.** Citer la phrase décisive dans sa langue d'origine, entre guillemets, puis l'expliquer dans la langue de l'utilisateur. Ne pas présenter une traduction comme le texte. Citations courtes.
- **Lire avant de citer.** Un extrait de recherche localise un texte ; ce n'est pas une citation.
- **Dire ce qui n'a pas été trouvé.** « Aucun article sur ce point dans le Code des douanes de X (2018) » est une réponse valable. Ne pas remplacer un texte manquant par celui d'un autre pays sans le dire.
- **Seul le texte officiel fait foi.** Pour une décision aux conséquences juridiques ou financières, l'utilisateur vérifie la publication officielle (journal officiel, administration des douanes) et, si besoin, consulte l'administration ou un professionnel agréé.

## Versions

- Par défaut, les outils d'article servent le texte **en vigueur** : le code publié avec ses actes modificatifs publiés (`version_status: in_force`, actes listés dans `amendments`). Nommer la version citée : « article 120 du Code des douanes du Togo (2018), modifié par la loi de finances 2023 ».
- `version_status: unverified` : les actes modificatifs n'ont pas pu être vérifiés ; dire que la version en vigueur n'a pas pu être établie et ne pas présenter le texte comme en vigueur.
- Pour une date passée, lire avec `as_of` ; pour l'évolution d'un texte, `lex_get_article_history`. Ne jamais présenter une rédaction passée, à venir ou datée comme le texte en vigueur ; dire laquelle (acte et date). Une date future, ou antérieure à l'édition publiée du texte de base, est refusée.
- Le texte de base est l'édition publiée détenue par le corpus, pas forcément la loi d'origine : si `base_edition_reserve` est présent, dire qu'elle peut déjà intégrer des modifications.
- Si le catalogue liste plusieurs versions d'un même code, dire laquelle a servi et pourquoi.
- Sans catalogue consulté, citer le document par son identifiant en disant que la version n'a pas été vérifiée, ou dépenser un appel `lex_get_catalog` si la date compte.

## Ce que les outils ne font pas

Le dire simplement plutôt qu'improviser :

- ils ne calculent pas les droits et taxes et ignorent exonérations, origine préférentielle et taxes nationales hors tarif (pour le Togo, le calcul se fait avec `duana_calculate_duties`) ;
- ils ne rendent ni décision de classement ni valeur en douane ;
- ils ne couvrent pas tous les pays ni tous les textes : le catalogue est la liste de ce qui existe.
