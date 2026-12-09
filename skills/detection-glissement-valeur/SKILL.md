---
name: detection-glissement-valeur
description: >-
  Détecte la fraude douanière par GLISSEMENT DE VALEUR dans les études
  documentaires (Togo / TEC CEDEAO / SYDONIA). Le fraudeur maximise la valeur
  des marchandises faiblement taxées et minore celle des marchandises fortement
  taxées, tout en gardant une valeur CAF totale plausible, afin de réduire le
  total des droits. Utiliser dès qu'il faut : répartir/ventiler une valeur CAF
  entre plusieurs articles d'une déclaration, contrôler la cohérence des valeurs
  article par article, calculer le coefficient de répartition (alpha = CAF/FOB),
  comparer valeur déclarée et valeur théorique proportionnelle au FOB facture,
  ou décomposer une valeur en FOB / Fret / Assurance. Déclencheurs : glissement
  de valeur, ventilation de valeur, répartition CAF, coefficient alpha,
  coefficient de répartition, minoration/majoration de valeur par article,
  fraude sur la valeur, étude documentaire douanière, DDU/SYDONIA multi-articles.
metadata:
  version: "0.2.0"
  author: Antaser
---

# Détection du glissement de valeur (contrôle documentaire douanier)

## 1. Principe de la fraude

Sur une déclaration à **plusieurs articles** frappés de **taux de droits différents**,
le fraudeur laisse la **valeur CAF totale à un niveau crédible** (proche de la facture
ou de la mercuriale) mais **déplace la valeur entre les lignes** :

- il **majore** la valeur des articles **faiblement taxés** (ex. DD 5 %) ;
- il **minore** la valeur des articles **fortement taxés** (ex. DD 20 %).

Le total de valeur paraît normal, mais le **total des droits est réduit**. C'est le
**glissement de valeur** (value shifting). Il est invisible à un simple contrôle du
total : il faut contrôler la **répartition article par article**.

## 2. Méthode du coefficient de répartition (α)

La ventilation correcte d'une valeur CAF entre les articles doit être **proportionnelle
au FOB réel de chaque article** (issu de la facture, lignes regroupées comme dans la
déclaration). On calcule un coefficient unique :

```
        Valeur CAF totale (FCFA)
α  =  ---------------------------
         Valeur FOB totale ($)
```

α exprime des FCFA de valeur CAF par dollar de FOB (il intègre à la fois le taux de
change ET l'incorporation fret + assurance).

Puis, pour chaque article i :

```
Valeur CAF théorique de l'article i  =  α × FOB_i ($)
```

Décomposition en composantes (selon la structure de la déclaration, ici FOB 80 % /
Fret 15 % / Assurance 5 % de la CAF — à recalculer sur chaque dossier) :

```
FOB_i        = part_FOB  × CAF_i
Fret_i       = part_Fret × CAF_i
Assurance_i  = part_Ass  × CAF_i     (FOB_i + Fret_i + Assurance_i = CAF_i)
```

Les parts se déduisent de la déclaration : part_FOB = FOB_total / CAF_total, etc.

## 3. Détection

Comparer, article par article, la **valeur CAF déclarée** à la **valeur CAF théorique**
`α × FOB_i` :

- article **fortement taxé** déclaré **en dessous** de α × FOB_i  → **minoration suspecte** ;
- article **faiblement taxé** déclaré **au-dessus** de α × FOB_i  → **majoration suspecte** ;
- si les deux coexistent sur la même déclaration → **glissement de valeur caractérisé**.

Chiffrer l'enjeu : recalculer les droits (DD, puis taxes) sur la **répartition α**
(proportionnelle au FOB) et comparer au montant déclaré. L'écart est le **droit éludé
par glissement**, même si la valeur CAF totale est inchangée.

## 4. Procédure pas à pas

1. Extraire de la **facture** le FOB par produit ; regrouper les lignes selon les
   articles de la déclaration (le fraudeur regroupe/masque souvent plusieurs produits).
2. Relever la **valeur CAF totale** et la structure FOB/Fret/Assurance de la déclaration.
3. Calculer **α = CAF_total / FOB_total($)**.
4. Calculer `CAF_i = α × FOB_i` pour chaque article, puis décomposer en FOB/Fret/Assurance.
5. Comparer à la valeur déclarée par article ; croiser avec les **taux DD** (TEC CEDEAO),
   lus dans Lex : `lex_hs_lookup` (`tec_org: "CEDEAO"`) ou `lex_get_tec_rates`
   (`tec_id: "tec_cedeao_2025"`), jamais dans un autre tarif.
6. Recalculer les droits sur la répartition α : `duana_calculate_duties` par article avec la
   CAF théorique et `dd_rate` (taux DD lu dans Lex, en fraction : `0.05` = 5 %), ou
   `duana_simulate_duties` (`base_customs_value` = CAF déclarée, `customs_value` = CAF
   théorique, `base_dd_rate` obligatoire) ; conclure sur le **droit éludé**.
7. Restituer un tableau : Article | FOB $ | CAF déclarée | CAF théorique (α×FOB) |
   FOB/Fret/Assurance | DD% | écart de droits.

## 5. Exemple vérifié — déclaration de démonstration (chiffres réels, référence anonymisée)

Valeur CAF totale déclarée = 16 019 700 FCFA ; FOB facture total = 8 768 USD.
**α = 16 019 700 / 8 768 = 1 827,06 FCFA/$**. Structure : FOB 80 % / Fret 15 % / Assur. 5 %.

| Article | DD | FOB $ | CAF déclarée | CAF théorique α×FOB | FOB (80%) | Fret (15%) | Assur. (5%) |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 Bouchons & préformes | 20 % | 6 568 | 6 163 200 | 12 000 158 | 9 600 126 | 1 800 024 | 600 008 |
| 2 « Sodium »/chimiques | 5 % | 995 | 1 492 500 | 1 817 929 | 1 454 343 | 272 689 | 90 897 |
| 3 Arôme | 10 % | 1 205 | 8 364 000 | 2 201 613 | 1 761 290 | 330 242 | 110 081 |
| **Total** | | 8 768 | 16 019 700 | 16 019 700 | 12 815 759 | 2 402 955 | 800 986 |

Lecture : l'article 1 (le **plus taxé, 20 %**) est déclaré à 6,16 M alors qu'il devrait
porter 12,00 M → **minoré** ; l'arôme (**10 %**) est déclaré à 8,36 M contre 2,20 M
théoriques → **majoré**. Valeur a été **glissée du 20 % vers le 10 %**.

Impact : DD déclaré = 2 143 665 ; DD sur répartition α = 2 711 089 →
**droit éludé par glissement ≈ 567 424 FCFA**, à **valeur CAF totale identique**.

## 6. Points de vigilance

- α se calcule avec le **FOB en devise de facturation** ; garder la cohérence des unités.
- Recalculer les parts FOB/Fret/Assurance **sur chaque dossier** (ne pas figer 80/15/5).
- La méthode teste la **répartition** ; elle est complémentaire du contrôle du **niveau**
  de la valeur totale (sous-évaluation globale). Ce plugin ne dispose d'aucune base de
  valeurs de référence : ne pas en citer, et le dire dans le constat.
- Le résultat est un **écart chiffré et motivé**, pas une infraction établie : le présenter
  avec son statut de preuve (`CALCULÉ`) et ses sources (facture, DDU, ligne Lex).
- Vérifier en parallèle le **classement tarifaire** (une fausse espèce peut accompagner
  le glissement) et le regroupement d'articles hétérogènes sous une seule ligne.
