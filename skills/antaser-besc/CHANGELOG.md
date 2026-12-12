# Journal des versions — skill antaser-besc

La version est déclarée dans le frontmatter de `SKILL.md`. Toute modification du
skill doit incrémenter la version et ajouter une entrée ici (un test l'impose).

## 2.0.2 — 2026-12-12

- `assets/icon.svg` : icône aux couleurs de la nouvelle identité Antaser (symbole « Strates »,
  pétrole et lagune), affichée par Codex et ChatGPT.

## 2.0.1 — 2026-09-03

- `references/errors-and-access.md` : précision sur les dossiers absents
  d'Antaser — fenêtre glissante d'environ 90 jours du portail d'origine,
  recherche par racine du numéro (version courante uniquement), relance
  possible par un opérateur via un scrape ciblé par numéro.

## 2.0.0 — 2026-09-02

Réécriture complète, alignée sur le serveur MCP Antaser 1.x (5 outils).

- `SKILL.md` restructuré : cinq outils en tableau, arbre de décision, règles de
  recherche (portée exacte de `q`, `ectn_number`, `bl_number`,
  `container_number`, seuil 3 mots / sémantique, borne 50, tri par ingestion),
  lecture en trois couches (recherche, fiche, PDF lu), pièces jointes avec
  `ordinal`, tableau des échecs, vérifications finales.
- `references/tools-and-fields.md` : entrées/sorties JSON exactes des cinq
  outils, dictionnaire de tous les champs (recherche, fiche, `shipment_details`
  par mode, sous-entrées, factures, connaissements, pièces), correspondances
  entre sources, 12 cas limites, 5 séquences d'appels.
- Nouveau `references/workflows.md` : 13 scénarios pas à pas (identifiant,
  texte, dossier complet, pièce jointe, toutes les pièces, BESC groupé,
  inventaire client/navire/période, comparaison, suivi conteneur/VIN,
  rapprochement facture ↔ BESC ↔ BL, refus d'accès, extraction en attente,
  hors périmètre).
- Nouveau `references/analysis-checklists.md` : contrôles d'identité (I1–I8),
  physiques (P1–P7), de valeur (V1–V9) avec règles par Incoterm, grille de
  gravité (bloquant / majeur / mineur / information), pièces attendues par
  mode, modèles de rapport et de synthèse, formulations à employer / éviter.
- Nouveau `references/errors-and-access.md` : catalogue exhaustif des
  messages `erreur` et des réponses HTTP des liens, chaîne de contrôle d'accès,
  plans et états d'abonnement (grâce 10 jours, lecture maintenue), filtres de
  données, rappels de connexion des clients, conduite en cas d'erreur.
- Nouveau `references/glossary.md` : BESC/ECTN, documents, transport, modes
  d'expédition, conteneurs, Incoterms, vocabulaire Antaser.
- Sécurité des liens de téléchargement (anonymes, 15 minutes, réutilisables)
  et sobriété sur les données personnelles explicitées.

## 1.1.0 — 2026-09-02

- Prise en charge de `antaser_lister_documents` et du paramètre `ordinal` de
  `antaser_telecharger_document` (plusieurs fichiers du même type sur un BESC).
- Noms d'outils canoniques `antaser_*` (les préfixes dépendent du client).
- Format d'erreur réel du serveur (clé `erreur`) documenté.

## 1.0.0 — 2026-08

- Version initiale : recherche, fiche détaillée, abonnement, téléchargement de
  documents, méthode d'analyse et de rapprochement.
