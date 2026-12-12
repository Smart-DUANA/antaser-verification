---
name: projet-ddu
description: >-
  Projet de DDU (déclaration en douane proposée) pour une importation au Togo
  à partir d'un BL, d'un BESC/ECTN ou d'un numéro de conteneur, puis
  confrontation avec la DDU de l'opérateur quand elle est fournie. À utiliser
  quand l'utilisateur demande « prépare un projet de DDU », « quelle
  déclaration aurait dû être déposée », « propose une déclaration pour ce
  BL/conteneur », ou quand le skill verifier-dossier n'a pas de DDU à contrôler.
metadata:
  version: "0.2.1"
  author: Antaser
---

# Projet de DDU (BL, BESC ou conteneur)

Identifiant du dossier : BL, BESC ou conteneur, suivi de l'année. Régime : celui indiqué par l'utilisateur, sinon `4000` (mise à la consommation directe), en le disant comme hypothèse ; vérifier l'intitulé avec `duana_get_regime_info`.

## Méthode

1. **Retrouver le dossier** avec le skill `antaser-besc`. Plusieurs candidats : rapprocher BL, conteneur, navire, ports et poids avant d'en retenir un ; sinon écrire « BESC candidat non confirmé ». Lire les pièces utiles (facture, BL, document d'exportation) ; examiner les pages scannées comme des images.
2. **Répertoire des marchandises** : de la facture globale au détail, ligne par ligne, de la déclaration d'exportation. Vérifier la concordance du FOB et du poids brut entre facture, BESC et BL ; chiffrer tout écart.
3. **Classer avec Lex** : les six premiers chiffres du code SH d'exportation mènent à la ligne TEC CEDEAO à dix chiffres qui les porte (`lex_hs_lookup`, `tec_org: "CEDEAO"` ; recherche par description : `lex_search_tec` avec `tec_id: "tec_cedeao_2025"`) ; prendre « Autres » si la sous-position est éclatée, sauf ligne nationale évidente. Ne jamais transposer les 7e et 8e chiffres du pays d'exportation. Si la désignation contredit le code d'exportation, garder le code d'exportation et noter en observation le classement suggéré (`lex_search_sh`, `lex_get_sh_position`), son taux et son effet en FCFA.
4. **Valoriser** : FOB converti au taux de change retenu (ordre de préférence et citation : skill `verifier-dossier`) ; fret au prorata du poids brut, assurance au prorata du FOB, avec `scripts/allocate_customs_value.py` du skill `controle-douanier-importations-togo-v1` ou un calcul montré.
5. **Déclaration proposée** : regroupement par taux de DD, onze articles au plus, fiscalité spécifique à part (`controle-douanier-importations-togo-v1`, `references/declaration-proposee.md`) ; total du scénario strict en parallèle.
6. **Liquider** chaque article avec `duana_calculate_duties` (code TEC, CAF en FCFA, régime, code additionnel vérifié par `duana_get_code_additionnel_info`, origine, poids brut, et `dd_rate` = taux DD lu dans Lex, en fraction). Comparer déclaration proposée et scénario strict avec `duana_simulate_duties` (`base_dd_rate` obligatoire).
7. **Présenter** le projet selon la règle de livrable du skill `verifier-dossier` (artefact HTML par défaut).

Toute question à l'utilisateur (BESC candidat à retenir, taux de change, régime, pièce manquante) passe par `AskUserQuestion`, avec options et recommandation en premier, selon la règle « Questions à l'utilisateur » du skill `verifier-dossier` ; jamais par une question écrite seulement dans la conversation.

DDU de l'opérateur fournie : la confronter article par article (code, poids, valeur, chaque taxe), appliquer le skill `detection-glissement-valeur` et chiffrer l'écart. Sans DDU, ne jamais présenter un complément de droits comme acquis.

Mention obligatoire : « Déclaration proposée, à confronter à la déclaration effectivement levée. Ne vaut ni dépôt, ni mainlevée, ni constat d'infraction. »
