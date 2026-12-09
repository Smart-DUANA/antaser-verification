# Construction de la déclaration proposée

## Statut

Nommer le résultat « Déclaration en douane proposée » ou « Projet de DDU ». Sans DDU de l'opérateur, ajouter « à confronter à la déclaration effectivement levée ».

La proposition ne vaut ni dépôt, ni mainlevée, ni constat d'infraction. Elle organise les données et la liquidation attendue, sous réserve de validation douanière.

## Colonnes par article

Chaque article proposé comporte au minimum :

- numéro d'article ;
- sous-position TEC à dix chiffres ;
- désignation douanière complète ;
- références ou familles composantes ;
- pays d'origine ;
- régime et code additionnel ;
- nombre et type de colis ;
- quantité et unité supplémentaire ;
- poids brut et net ;
- FOB, fret, assurance et CAF en FCFA ;
- taux DD et ADA ;
- base, taux et montant de chaque taxe ;
- source Lex et statut du corpus ;
- statut de preuve et réserve.

## Limite de 11 articles

Construire d'abord le scénario strict. Pour chaque candidat au regroupement, comparer :

```text
Sous-position TEC
Taux DD
Taux ADA et autres accises
Taxations spécifiques
Unité statistique
Origine et préférence
Régime et code additionnel
Restrictions ou certificats
Règles de base et d'arrondi
```

Regrouper seulement si ces conditions sont identiques et si la désignation de portage reste exacte. Afficher toutes les sous-positions et tous les produits composant l'article.

Ne pas absorber dans une ligne générique une marchandise soumise à une fiscalité ou une réglementation différente. Si plus de 11 articles juridiquement distincts subsistent, proposer plusieurs DDU.

## Équilibre des valeurs

Les totaux de la déclaration proposée reproduisent exactement :

- poids brut et net disponibles ;
- FOB converti ;
- fret réel ;
- assurance réelle ;
- CAF.

Tout résidu d'arrondi est affecté de façon déterministe et documentée. Aucune ligne ne reçoit un montant négatif pour forcer l'équilibre.

## Comparaison future

Prévoir, pour chaque article proposé, de quoi recevoir la DDU : numéro et date, article DDU correspondant, code, poids, valeur et taxes déclarés, méthode de correspondance (`directe` ou `inférence`), écart par produit, article et taxe.
