# Acquisition et vérification des pièces

## Ordre de recherche

1. Inventorier les pièces fournies par l'utilisateur sans les modifier.
2. Extraire les identifiants visibles : BESC/ECTN, BL, conteneur, facture, navire, manifeste, importateur, exportateur et dates.
3. BESC connu : `antaser_obtenir_besc` avec le numéro exact.
4. Seulement un BL ou un conteneur : `antaser_rechercher_besc` (`bl_number` ou `container_number`), puis recouper importateur, exportateur, navire, ports, dates, poids et valeur avant de retenir un résultat.
5. Inventorier les pièces jointes (`antaser_lister_documents`) et ne lire que les documents utiles : BESC (`ectn_pdf`), facture (`invoice`), BL (`bill_of_lading`), document douanier d'exportation (`customs_doc`). Un BESC peut porter plusieurs fichiers du même type : préciser l'`ordinal`.
6. Comparer chaque pièce retrouvée aux pièces fournies et conserver les deux versions en cas de divergence.

## Utilisation d'Antaser

Suivre le skill `antaser-besc`. `antaser_telecharger_document` renvoie un lien temporaire de 15 minutes : il permet de lire la pièce, il ne constitue pas une archive. Noter la référence du BESC et la date de consultation, vérifier le nombre de pages lues. Ne jamais recopier le lien dans un livrable.

## Correspondances multiples

Ne pas choisir le premier résultat par défaut. Construire un tableau de rapprochement :

| Critère | Valeur fournie | BESC candidat | Concordance |
|---|---|---|---|
| BL | | | Oui/Non |
| Conteneur | | | Oui/Non |
| Importateur | | | Oui/Non |
| Exportateur | | | Oui/Non |
| Navire et voyage | | | Oui/Non |
| Ports | | | Oui/Non |
| Poids brut | | | Écart |
| Valeur FOB/fret | | | Écart |

Retenir un BESC seulement lorsque les identifiants forts concordent. Sinon écrire « BESC candidat non confirmé » et poursuivre.

## Contenu documentaire minimal

Pour proposer une déclaration détaillée avec liquidation, réunir au minimum :

- facture détaillée ou document équivalent ;
- description suffisamment précise des marchandises ;
- quantités et valeurs ;
- poids brut total et, si possible, poids par ligne ;
- fret réel ;
- assurance réelle ou base permettant de la déterminer ;
- origine et régime envisagés ;
- BESC ou BL permettant le rapprochement logistique.

Un classement provisoire peut être préparé sans tous les montants. Une liquidation chiffrée n'est pas présentée comme complète si la valeur, le fret, l'assurance, le poids ou le régime restent inconnus.

## Échecs et arrêt

En cas d'échec, essayer successivement BESC, BL et conteneur. Après l'échec des identifiants disponibles, consigner l'indisponibilité et les pièces à obtenir autrement. Ne pas contourner un refus d'accès ou une limite d'abonnement : l'expliquer avec `antaser_mon_abonnement`.
