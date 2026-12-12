<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/antaser-horizontal-inverse.svg">
    <img src="assets/antaser-horizontal.svg" alt="Antaser" width="320">
  </picture>
</p>

# Antaser — vérification des importations

Plugin de vérification de bout en bout d'une importation au Togo qui a un BESC. Un seul connecteur : **Antaser**, qui donne accès aux BESC et relaie, pour les abonnés actifs, les outils de DUANA (fiscalité, liquidation) et de Lex (corpus douanier). Aucun compte DUANA ni Lex n'est nécessaire.

## Parcours

1. **BESC** : recherche, détail et pièces jointes (facture, BL, document d'exportation).
2. **DDU** : lecture du XML SYDONIA ou du PDF, confrontation au BESC et à la facture.
3. **Classement et corpus** : position SH, notes et règles générales interprétatives, ligne TEC CEDEAO et taux, articles du code des douanes, cités avec leur version.
4. **Valeur** : reconstitution FOB, fret, assurance, CAF ; détection du glissement de valeur entre articles ; doctrine d'évaluation de l'OMD.
5. **Liquidation et simulation** : régime, code additionnel, calcul par article, comparaison déclaré / proposé, contre-vérification indépendante.
6. **Constat motivé avec sources** : livré par défaut comme un artefact HTML complet.

## Contenu

| Élément | Rôle |
|---|---|
| skill `verifier-dossier` | Parcours de bout en bout et constat (point d'entrée) |
| skill `controle-douanier-importations-togo-v1` | Méthode de contrôle, matrice des preuves, script de répartition de la valeur |
| skill `detection-glissement-valeur` | Répartition de la valeur entre articles à taux différents |
| skill `projet-ddu` | Déclaration proposée à partir d'un BL, d'un BESC ou d'un conteneur |
| skill `antaser-besc` | Recherche et lecture des BESC et de leurs pièces |
| skill `lex-corpus` | Lecture et citation du corpus douanier |
| skill `contre-verification-liquidation` | Contre-calcul indépendant de la liquidation (tous clients) |
| agent `verificateur-liquidation` | Même contre-calcul, dans un contexte séparé (Claude) |
| `projet/instructions.md` | Instructions du projet « Contrôle de dossiers » (Claude ou ChatGPT) |

## Installation

**Recommandé : depuis GitHub, avec mises à jour automatiques.**

- **Claude (application de bureau, claude.ai, Cowork)** : page des plugins, **Ajouter** > **Ajouter un marketplace**, saisir `Smart-DUANA/antaser-verification`, activer la synchronisation automatique, puis installer **antaser-verification**.
- **Claude Code** :

  ```text
  /plugin marketplace add Smart-DUANA/antaser-verification
  /plugin install antaser-verification@antaser
  ```

  Puis, dans `/plugin` > Marketplaces, activer la mise à jour automatique du marketplace `antaser`.

- **Codex (OpenAI)** :

  ```text
  codex plugin marketplace add Smart-DUANA/antaser-verification
  codex plugin add antaser-verification@antaser
  codex mcp login antaser
  ```

  Mises à jour : `codex plugin marketplace upgrade`.
- **ChatGPT (offres Business, Enterprise, Edu)** : l'administrateur de l'espace de travail importe le dépôt `Smart-DUANA/antaser-verification` comme marketplace (console d'administration, **Plugins** > **Ajouter** > **Importer un marketplace**). ChatGPT vérifie les mises à jour chaque jour.

Dans ChatGPT et Codex, la contre-vérification de la liquidation passe par le skill `contre-verification-liquidation` : ces clients n'utilisent pas l'agent.

**Autre possibilité : le zip** du portail Antaser (page **Outils IA**), à importer comme plugin depuis un fichier. Il faut alors le réimporter à chaque nouvelle version.

Ensuite, connectez le connecteur **Antaser** avec votre compte (OAuth) : l'URL est `https://antaser-mcp.zakarius.com/mcp/`.

Les outils `duana_*` et `lex_*` sont réservés aux abonnements actifs, avec un quota journalier selon la formule. L'outil `antaser_mon_abonnement` explique un accès refusé.

## Projet « Contrôle de dossiers »

Pour traiter les dossiers dans un projet Claude ou ChatGPT :

1. Installer le plugin et connecter le connecteur Antaser (voir ci-dessus).
2. Créer un projet, par exemple « Contrôle de dossiers Antaser ».
3. Coller le contenu de `projet/instructions.md` dans les instructions du projet. La page **Outils IA** du portail l'affiche avec un bouton Copier.
4. Déposer dans les fichiers du projet les notes de service sur les taux de change en vigueur, et le barème des taxes s'il a changé.
5. Dans une conversation du projet, activer le connecteur Antaser, désactiver les anciens connecteurs DUANA et Lex, puis donner un numéro de BL, de BESC ou de conteneur.

Sans plugin (offres ChatGPT sans import de marketplace), joindre aussi au projet les fichiers `SKILL.md` des skills.

À chaque nouvelle version du plugin, recoller les instructions si elles ont changé.

## Limites

- Aucune base de valeurs de référence : le contrôle de la valeur porte sur sa reconstitution et sa répartition, pas sur son niveau.
- Le constat est une aide à la vérification : il ne vaut ni décision administrative ni constat d'infraction ; seul le texte officiel fait foi.

## Licences

Plugin propriétaire Antaser (voir `LICENSE`) : le dépôt est public pour l'installation et les mises à jour, pas pour la réutilisation. Le skill `lex-corpus` est adapté de [Smart-DUANA/lex-duana-ai](https://github.com/Smart-DUANA/lex-duana-ai), sous licence MIT (texte dans `skills/lex-corpus/LICENSE`).
