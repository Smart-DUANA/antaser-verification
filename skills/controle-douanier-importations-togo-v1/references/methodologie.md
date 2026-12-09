# Méthodologie de contrôle de bout en bout

## 1. Identifier le dossier

Choisir un identifiant stable dans cet ordre : numéro DDU, numéro BESC, numéro BL, numéro de conteneur. Inventorier les pièces fournies (nom, nombre de pages, date) sans les modifier.

## 2. Retrouver et rapprocher les pièces

Appliquer `acquisition-pieces.md`. Relier BESC, BL, conteneurs, facture, exportation, navire, manifeste, importateur et exportateur. Signaler :

- pièce absente ou illisible ;
- document tronqué ;
- numéro ou conteneur divergent ;
- facture de version différente ;
- poids, quantité ou valeur non rapprochés ;
- BESC candidat non confirmé.

## 3. Construire le répertoire exhaustif des marchandises

Créer une ligne par référence commerciale ou produit objectivement distinct. Relever :

- référence, désignation, marque, modèle, composition, usage et présentation ;
- origine, quantité, unité, colis, poids brut et poids net ;
- prix unitaire, montant, devise et incoterm ;
- code et désignation d'exportation ;
- restrictions, certificats et unités supplémentaires ;
- source, page ou ligne de chaque donnée.

Consolider des lignes uniquement lorsqu'elles décrivent exactement la même marchandise et le même traitement fiscal. Garder le détail des lignes sources.

## 4. Reconstituer la valeur en douane

Déterminer l'incoterm et la nature des montants disponibles. Convertir au taux de change retenu (ordre de préférence et citation : skill `verifier-dossier`) en conservant devise, taux, source et date.

Lorsque FOB, fret et assurance globaux sont connus :

```text
Fret_i      = Fret_total × PB_i / PB_total
Assurance_i = Assurance_totale × FOB_i / FOB_total
CAF_i       = FOB_i + Fret_i + Assurance_i
```

Utiliser `scripts/allocate_customs_value.py` pour une répartition exacte au franc. Conserver les valeurs avant arrondi et l'affectation des résidus.

Si le poids par ligne manque, ne pas présenter une répartition par poids comme établie. Chercher la liste de colisage, les sous-entrées du BESC, les poids unitaires ou la documentation du fabricant. À défaut, présenter une hypothèse séparée et chiffrer son effet.

Sur une déclaration à plusieurs articles et taux différents, appliquer le skill `detection-glissement-valeur`.

## 5. Classer chaque produit

Appliquer `classement-liquidation.md`. Pour chaque produit :

1. réunir les caractéristiques objectives utiles ;
2. relever le code export sans le traiter comme décision finale ;
3. chercher la position SH (`lex_search_sh`), lire ses notes (`lex_get_sh_position`) et appliquer les règles générales interprétatives ;
4. obtenir la ligne TEC CEDEAO et ses taux (`lex_hs_lookup`, `tec_org: "CEDEAO"`) ;
5. conserver désignation, code, taux, unité, version, statut et identifiant de citation ;
6. documenter les alternatives et la raison de leur rejet.

## 6. Construire la déclaration proposée

Appliquer `declaration-proposee.md`. Produire d'abord un scénario strict, puis une version opérationnelle de 11 articles au plus. Si la limite ne peut être respectée sans regroupement trompeur, proposer plusieurs déclarations.

## 7. Liquider la proposition

Vérifier régime et code additionnel (`duana_get_regime_info`, `duana_get_code_additionnel_info`). Liquider article par article avec `duana_calculate_duties` et montrer bases, taux, arrondis et montants. Paramètres d'une taxe : `duana_get_tax_info` ; liste des taxes : `duana_list_taxes`.

En l'absence de DDU actuelle, conclure sur :

- les droits et taxes théoriques de la proposition ;
- les hypothèses et réserves ;
- les informations à obtenir avant dépôt ;
- le tableau prêt à recevoir la DDU réelle.

## 8. Confronter à la DDU lorsqu'elle existe

Avec un PDF seulement, relever au minimum articles, codes, poids, valeurs, régime et montants visibles. Avec le XML, reproduire exactement articles et taxes (`ddu-xml.md`).

Comparer :

- présence ou omission de produits ;
- code export, code DDU et code TEC proposé ;
- poids brut, poids net, FOB, fret, assurance et CAF ;
- DD, ADA et autres taxes ;
- taxes globales et total ;
- complément ou trop-perçu potentiel, chiffré avec `duana_simulate_duties`.

Un complément n'est définitif qu'après reproduction fiable de la DDU et de la proposition sur des bases comparables.

## 9. Conclure selon le niveau de preuve

Utiliser une qualification explicite :

- `Contrôle complet et rapproché` ;
- `Proposition complète, DDU non disponible` ;
- `Classement proposé, liquidation provisoire` ;
- `Contrôle partiel bloqué par pièces manquantes`.

La conclusion dit ce qui est certain, ce qui est proposé, ce qui manque et l'action suivante.
