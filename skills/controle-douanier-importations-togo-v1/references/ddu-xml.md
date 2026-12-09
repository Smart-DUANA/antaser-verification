# DDU XML SYDONIA

## Rôle

Le XML reproduit la DDU effectivement levée : articles, valeurs ventilées, bases, taux, arrondis et montants. Il n'est pas nécessaire pour construire une première déclaration proposée, et il ne remplace jamais les documents commerciaux pour corriger la valeur.

## Lecture

Appeler `duana_parse_ddu_xml` avec le contenu XML intégral (`xml_content`). L'outil renvoie l'en-tête, les articles, les valeurs, les codes SH et la taxation SYDONIA, sans appel réseau ni analyse historique. Plusieurs DDU : un appel par fichier. Si l'appel échoue, relever les mêmes données sur le PDF et le dire.

## Données à retenir

### En-tête

- bureau, type, régime, enregistrement, liquidation et quittance ;
- manifeste, déclarant, destinataire, exportateur et origine ;
- moyen de transport, BL, BESC, conteneurs, colis et nombre d'articles ;
- facture, fret, assurance, CAF, taxes articles, taxes globales et total ;
- devise et taux de change déclarés (une des sources possibles du taux retenu).

### Articles

- numéro, code, désignation, origine, régime et méthode de valeur ;
- colis, unités supplémentaires, poids brut et net ;
- facture, fret, assurance, autres coûts, déductions, CAF et valeur statistique ;
- taxes avec code, base, taux, montant et mode de paiement.

## Rapprochements

Calculer et conserver, y compris lorsqu'ils valent zéro :

```text
Somme factures articles − facture en-tête
Somme frets articles − fret en-tête
Somme assurances articles − assurance en-tête
Somme CAF articles − CAF en-tête
Somme lignes de taxes − taxes articles
Taxes articles + taxes globales − total DDU
Montant taxe XML − montant recalculé (duana_calculate_duties)
Base taxe XML − base reconstituée
```

Les formules de base et d'arrondi se déterminent à partir du texte applicable et de la reproduction effective du XML. Ne pas généraliser une particularité observée sur un dossier ou un opérateur.

## Ventilation déclarée

La ventilation facture/fret/assurance inscrite dans la DDU explique ce qui a été déclaré. Pour la proposition, utiliser les montants réels et les règles de répartition documentées. Toute ventilation forfaitaire reste identifiée comme celle de la déclaration.
