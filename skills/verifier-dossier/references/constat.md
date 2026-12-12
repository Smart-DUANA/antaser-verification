# Constat motivé : plan et règles

Le constat est livré par défaut comme un **artefact HTML complet**. Il doit pouvoir être relu par un vérificateur qui n'a pas suivi les appels d'outils : chaque conclusion renvoie à ses preuves.

## Artefact HTML

- Une seule page autonome : `<!DOCTYPE html>`, `lang="fr"`, styles dans une balise `<style>`, aucune ressource externe ni script nécessaire à la lecture.
- Lisible à l'écran et à l'impression (`@media print` : pas de fond sombre, tableaux non coupés, en-tête de dossier répété si possible).
- Sobre : une police système, des tableaux à lignes fines, les montants alignés à droite, les écarts signalés par une couleur et par un libellé (jamais par la couleur seule).
- Statuts de preuve affichés en étiquettes (`SOURCE`, `CALCULÉ`, `PROPOSÉ`, `MANQUANT`, `DIVERGENT`…).
- Sommaire en tête renvoyant aux sections ; sources en fin de page.
- Ne mettre dans l'artefact que des données du dossier : aucune clé, aucun lien de téléchargement temporaire (ils expirent en 15 minutes).

Dans la conversation, ne donner qu'un résumé : qualification, écart total, trois constats principaux au plus. Si le client ne peut pas afficher d'artefact, rédiger le constat dans la conversation avec le même plan (titres et tableaux Markdown). Pour un document ou un tableur demandé dans Claude, préférer un Doc Claude ou un classeur Claude à un fichier Word ou Excel.

## Identité visuelle Antaser

- Bandeau d'en-tête : le symbole Antaser à gauche, suivi du mot « Antaser » en texte (police système, graisse 700), puis le titre de la page. Coller le symbole tel quel, sans le redessiner ni le recolorer :

  ```html
  <svg viewBox="0 0 256 256" width="28" height="28" role="img" aria-label="Antaser"><path fill="#0E2F3B" d="M104 28 L152 28 L174.68 82 L81.32 82 Z M77.12 92 L121.12 92 L104.32 132 L60.32 132 Z M134.88 92 L178.88 92 L195.68 132 L151.68 132 Z M37.64 186 L81.64 186 L64 228 L20 228 Z M174.36 186 L218.36 186 L236 228 L192 228 Z"/><path fill="#16A394" d="M56.12 142 L199.88 142 L214.16 176 L41.84 176 Z"/></svg>
  ```

- Couleurs : titres et bandeau en pétrole `#0E2F3B` ; filets et repères en lagune `#16A394` ; liens et libellés d'accent en lagune foncée `#0B7A6F` (lisible sur blanc). Fond blanc ; à l'impression, aucun fond coloré.
- Le logo identifie l'outil qui a produit la page, pas l'administration : n'y ajouter aucun emblème, sceau ou armoirie officiels.

## En-tête

- Dossier : numéro BESC/ECTN retenu, BL, conteneurs, numéro et date de la DDU (ou « DDU non disponible »).
- Qualification globale, une seule parmi :
  - `Contrôle complet et rapproché` ;
  - `Proposition complète, DDU non disponible` ;
  - `Classement proposé, liquidation provisoire` ;
  - `Contrôle partiel bloqué par pièces manquantes`.
- Taux de change retenu, avec sa source et sa date.

## 1. Pièces et rapprochement

Tableau : pièce, référence, source (Antaser, fichier fourni), état (lue, absente, illisible, divergente). Puis les écarts de rapprochement BESC / BL / facture / DDU (FOB, poids, colis, conteneurs, parties), chacun chiffré.

## 2. Marchandises et classement

Un tableau par article :

| Article | Désignation | Code export | Code déclaré | Code proposé | DD déclaré | DD Lex | Statut | Source Lex |
|---|---|---|---|---|---|---|---|---|

Sous le tableau, pour chaque écart de classement : la note ou la règle générale interprétative citée (texte court entre guillemets), les alternatives écartées et pourquoi.

## 3. Valeur

- Reconstitution : FOB (devise et FCFA), fret, assurance, CAF par article et au total, avec la formule de répartition et les résidus d'arrondi.
- Glissement de valeur (si plusieurs articles à taux différents) : coefficient α, tableau CAF déclarée / CAF théorique, droit éludé par glissement.
- Doctrine d'évaluation citée, s'il y a lieu.
- Mention : « Aucune comparaison avec des valeurs de référence n'a été effectuée. »

## 4. Liquidation

- Liquidation déclarée (reproduite depuis la DDU) et liquidation proposée (`duana_calculate_duties`), taxe par taxe et article par article.
- Simulation `duana_simulate_duties` déclaré contre proposé.
- Mention : les liquidations DUANA sont indicatives ; pour chaque article, le taux de DD retenu et la ligne Lex (édition, version) d'où il vient.
- Écart total en FCFA, signe compris (complément ou trop-perçu), et sa décomposition par cause : classement, valeur, glissement, régime ou code additionnel.
- Résultat de la contre-vérification (agent `verificateur-liquidation` ou skill `contre-verification-liquidation`) si elle a été faite.

## 5. Constat

Une liste numérotée de constats. Chaque constat contient :

1. le fait, en une phrase ;
2. son statut de preuve ;
3. ses sources (pièce et page, article Lex cité avec sa version, calcul DUANA) ;
4. son effet chiffré, s'il en a un ;
5. la suite à donner (pièce à obtenir, vérification physique, question à l'opérateur).

Distinguer nettement ce qui est établi (`SOURCE`, `RAPPROCHÉ`, `CALCULÉ`) de ce qui est proposé ou inféré.

## 6. Sources

Liste finale : BESC et pièces consultées ; articles, positions SH et lignes TEC cités (document, disposition, version, statut `staging` le cas échéant) ; outils de calcul utilisés ; taux de change.

## 7. Reste à obtenir

Pièces ou informations manquantes, et ce que chacune permettrait de conclure.

## Mention finale obligatoire

« Constat d'aide à la vérification, établi à partir des pièces et sources citées. Il ne vaut ni décision administrative, ni constat d'infraction ; seul le texte officiel fait foi. »

## Style

- Phrases courtes, chiffres en FCFA avec séparateur de milliers.
- Citer le texte légal dans sa langue, entre guillemets, puis l'expliquer.
- Pas d'adjectif sur l'opérateur : décrire les faits et les écarts.
