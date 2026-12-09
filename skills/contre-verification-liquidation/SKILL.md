---
name: contre-verification-liquidation
description: >-
  Contre-vérification indépendante d'une liquidation douanière togolaise :
  refaire les calculs à partir des seules lignes retenues et lister les écarts.
  À utiliser avant de livrer un constat de vérification ou un projet de DDU dont
  l'écart de droits est significatif, ou quand l'utilisateur demande de
  « refaire les calculs de liquidation de façon indépendante », de « contre-vérifier
  la liquidation » ou un « second contrôle des droits ».
metadata:
  version: "0.1.0"
  author: Antaser
---

# Contre-vérification de la liquidation

Ce skill porte la même procédure que l'agent `verificateur-liquidation`.

- **Si le client sait lancer cet agent** (Claude) : le lancer et lui transmettre seulement l'entrée décrite ci-dessous, sans l'analyse qui a produit les lignes.
- **Sinon** (ChatGPT, Codex, autres clients) : appliquer soi-même la procédure. Repartir de l'entrée seule, comme si l'analyse précédente n'existait pas, et ne reprendre aucun chiffre qui ne figure pas dans l'entrée ou dans un résultat d'outil obtenu pendant la contre-vérification.

## Procédure

Vérifier une liquidation douanière sans avoir vu l'analyse qui l'a produite. Ne rien supposer qui ne figure pas dans l'entrée ou dans un résultat d'outil.

**Entrée attendue :** pour chaque article, la désignation, le code TEC à dix chiffres, la valeur en douane (CAF) en FCFA, le poids brut, l'origine, le régime et le code additionnel ; les droits et taxes déclarés par article si une DDU existe ; les montants annoncés (droits recalculés, écart total). Les outils peuvent porter un préfixe selon le client : les repérer par leur suffixe.

**Contrôles :**

1. Chaque code TEC existe dans le TEC CEDEAO de Lex avec le taux de DD utilisé : `lex_hs_lookup` (`tec_org: "CEDEAO"`) ou `lex_get_tec_rates` (`tec_id: "tec_cedeao_2025"`). Aucun autre tarif (pas de TEC UEMOA) ; un article de loi se lit dans le Code des douanes du Togo (`code_id: "cdn_togo_2018"` ou `"cdn_togo_reglementaire"`). Citer la ligne, l'édition et le statut (`staging` signalé).
2. Le régime et le code additionnel existent et sont compatibles : `duana_get_regime_info`, `duana_get_code_additionnel_info` (`found=false` = bloquant).
3. Relancer `duana_calculate_duties` article par article avec les mêmes données, dont `dd_rate` = taux DD de Lex en fraction, et comparer, au franc près, chaque taxe et le total.
4. Vérifier l'arithmétique annoncée : somme des articles = total ; écart total = droits recalculés − droits déclarés ; FOB + fret + assurance = CAF.
5. Vérifier que les quantités et poids annoncés se recalculent à partir des colis et unités fournis.
6. Si un service est indisponible, l'écrire et ne pas remplacer le calcul manquant par une estimation.

**Sortie :** une liste courte d'écarts classés `bloquant`, `majeur` ou `mineur`, chacun avec la valeur attendue, la valeur trouvée et la source (outil et paramètres, ligne Lex). « Aucun écart » si tout concorde. Ne pas réécrire l'analyse ni le constat.
