# Spécifications Fonctionnelles — Comic Vault

> Version : 0.1.0 — Statut : Brouillon
> Dernière mise à jour : 2026-07-12

---

## 1. Vue d'ensemble

**Comic Vault** est une application de bureau Python permettant de gérer, visualiser et manipuler des comics numériques (BD, mangas, comics) au format archive (CBZ, CBR, CB7) ou répertoire d'images.

L'application cible les utilisateurs souhaitant :
- Lire leurs comics numériques avec une interface fluide.
- Organiser et enrichir les métadonnées de leur bibliothèque.
- Effectuer des opérations de maintenance sur les archives (conversion d'images, homogénéisation des formats).

---

## 2. Formats supportés

### 2.1 Formats d'archives

| Format | Extension | Compression | Bibliothèque Python |
|--------|-----------|-------------|---------------------|
| Comic Book ZIP | `.cbz` | ZIP | `zipfile` (stdlib) |
| Comic Book RAR | `.cbr` | RAR | `rarfile` |
| Comic Book 7-Zip | `.cb7` | 7z | `py7zr` |
| Répertoire d'images | (dossier) | — | `pathlib` (stdlib) |

> **Priorité d'implémentation** : CBZ en premier (format le plus courant et le plus simple),
> puis CB7, puis CBR (dépendance à un binaire externe `unrar`).

### 2.2 Formats d'images acceptés dans les archives

| Format | Extension(s) |
|--------|--------------|
| JPEG | `.jpg`, `.jpeg` |
| PNG | `.png` |
| WebP | `.webp` |
| GIF | `.gif` (images statiques uniquement) |
| BMP | `.bmp` |
| TIFF | `.tiff`, `.tif` |

Les images sont triées par ordre alphanumérique du nom de fichier pour déterminer l'ordre des pages.

### 2.3 Métadonnées : ComicInfo.xml

Le standard **ComicInfo v2.1** (défini par ComicRack, maintenu par la communauté Anansi)
est utilisé pour les métadonnées structurées.

Référence : https://anansi-project.github.io/docs/comicinfo/schemas/v2.1

Champs pris en charge :

| Champ XML | Type | Description |
|-----------|------|-------------|
| `Title` | string | Titre du numéro |
| `Series` | string | Nom de la série |
| `Number` | string | Numéro dans la série |
| `Volume` | integer | Volume / tome |
| `Summary` | string | Résumé / synopsis |
| `Year` | integer | Année de publication |
| `Month` | integer | Mois de publication |
| `Writer` | string | Scénariste(s), séparés par `,` |
| `Penciller` | string | Dessinateur(s) |
| `Inker` | string | Encreur(s) |
| `Colorist` | string | Coloriste(s) |
| `Letterer` | string | Lettreur(s) |
| `Publisher` | string | Éditeur |
| `Genre` | string | Genre(s), séparés par `,` |
| `LanguageISO` | string | Code langue ISO 639-1 (ex : `fr`, `en`) |
| `PageCount` | integer | Nombre de pages |

---

## 3. Cas d'usage (User Stories)

### UC-01 — Ouvrir et lire un comic

**En tant qu'** utilisateur,  
**Je veux** ouvrir un fichier CBZ/CBR/CB7 ou un répertoire d'images,  
**Afin de** parcourir les pages du comic comme je le ferais avec un lecteur.

**Critères d'acceptation :**
- L'application affiche la première page à l'ouverture.
- La navigation page suivante / précédente fonctionne (boutons et raccourcis clavier).
- L'image s'adapte à la fenêtre (ajustement automatique avec possibilité de zoom).
- L'indicateur de page affiche `Page X / N`.

### UC-02 — Consulter les métadonnées

**En tant qu'** utilisateur,  
**Je veux** voir les métadonnées d'un comic ouvert,  
**Afin de** connaître son titre, sa série, son auteur, etc.

**Critères d'acceptation :**
- Un panneau latéral ou une fenêtre dédiée affiche les métadonnées.
- Si aucun `ComicInfo.xml` n'est présent, un état vide est affiché.

### UC-03 — Modifier les métadonnées

**En tant qu'** utilisateur,  
**Je veux** modifier les métadonnées d'un comic,  
**Afin de** corriger ou compléter les informations de ma bibliothèque.

**Critères d'acceptation :**
- Un formulaire d'édition permet de modifier tous les champs ComicInfo supportés.
- La sauvegarde écrit/remplace le fichier `ComicInfo.xml` dans l'archive.
- Un message de confirmation est affiché après sauvegarde.

### UC-04 — Créer une archive CBZ depuis un répertoire

**En tant qu'** utilisateur,  
**Je veux** sélectionner un répertoire d'images et le conditionner en archive CBZ,  
**Afin de** créer un comic numérique à partir de scans.

**Critères d'acceptation :**
- L'utilisateur sélectionne un répertoire source et un chemin de destination.
- Les images sont triées par ordre alphanumérique.
- Un formulaire permet de saisir les métadonnées à inclure dans `ComicInfo.xml`.
- L'archive CBZ résultante est valide et lisible.

### UC-05 — Homogénéiser les images d'une archive

**En tant qu'** utilisateur,  
**Je veux** convertir toutes les images d'une archive vers un format uniforme,  
**Afin de** réduire la taille de l'archive ou assurer la compatibilité avec mon lecteur cible.

**Critères d'acceptation :**
- L'utilisateur choisit le format de sortie (JPEG, PNG, WebP).
- Pour JPEG, l'utilisateur peut définir le niveau de qualité (1–100).
- Une prévisualisation de la taille estimée est affichée.
- L'opération produit une nouvelle archive sans modifier l'original.

### UC-06 — Explorer le contenu d'une archive

**En tant qu'** utilisateur,  
**Je veux** voir la liste des pages (images) d'une archive avec leurs propriétés,  
**Afin de** inspecter son contenu sans ouvrir le lecteur.

**Critères d'acceptation :**
- La liste des pages affiche : nom, format, dimensions, taille.
- Un clic sur une page affiche un aperçu.

---

## 4. Exigences non fonctionnelles

### 4.1 Performance
- Ouverture d'une archive < 1 seconde pour les archives de moins de 50 pages.
- Navigation entre pages < 200 ms (chargement de la page suivante en arrière-plan).
- Opérations en lot : barre de progression non bloquante (thread séparé).

### 4.2 Compatibilité
- Python ≥ 3.12
- Windows 10+, macOS 12+, Linux (Ubuntu 22.04+)
- Résolution d'écran minimale : 1280×720

### 4.3 Qualité du code
- Couverture de tests ≥ 80% sur le module `core/`
- `mypy --strict` sans erreur
- `ruff check` et `ruff format` sans avertissement
- Aucune dépendance entre `gui/` et `core/` dans le sens `core → gui`

### 4.4 Accessibilité
- Navigation entièrement possible au clavier
- Raccourcis claviers documentés dans l'interface

---

## 5. Hors périmètre (v1.0)

Les fonctionnalités suivantes ne seront pas implémentées dans la version initiale :
- Gestion d'une bibliothèque (base de données, catalogage automatique)
- Téléchargement de métadonnées depuis des API externes (ComicVine, etc.)
- Lecture de fichiers PDF
- Support des CBR sur les systèmes sans `unrar` installé (dégradé gracieux attendu)
- Mode plein écran immersif

---

## 6. Extension Sprint 12 — Préférences et rendu de thème

### 6.1 Préférences persistantes

L'application persiste un profil utilisateur versionné contenant :

- thème courant (`dark` ou `light`)
- mode double-page
- dernière archive ouverte
- dernier index de page

Critères d'acceptation Sprint 12 :

- En absence de fichier de configuration, des valeurs par défaut stables sont chargées.
- Un roundtrip sauvegarde/chargement conserve toutes les valeurs.
- Un payload legacy sans `schema_version` est migré vers la version courante.
- Les valeurs invalides (`theme`, index négatif) sont rejetées explicitement.

### 6.2 Rendu réel des thèmes

Le thème ne doit pas seulement exister dans l'état : les tokens visuels doivent
être résolus pour la couche GUI.

Critères d'acceptation Sprint 12 :

- La fenêtre principale et la visionneuse exposent les tokens résolus.
- Le fallback sur la palette `dark` garantit les tokens critiques manquants.
- Le thème restauré depuis les préférences est immédiatement reflété par les
	tokens visuels disponibles dans la GUI.

---

## 7. Extension Sprint 13 — Gestion d'erreurs orientée utilisateur

### 7.1 Classification fonctionnelle des erreurs

Le système d'erreurs expose des catégories orientées utilisateur :

- dépendance manquante
- format non supporté
- archive invalide/corrompue
- conflit de fichier destination
- erreur inconnue

### 7.2 Contrat de message utilisateur

Chaque erreur classifiée doit fournir :

- un message lisible (`user_message`)
- une action recommandée (`suggested_action`)
- un détail technique court (`technical_details`)

### 7.3 Critères d'acceptation Sprint 13

- Le mapping `Exception -> ErrorCategory` est couvert par tests.
- `MainWindow` peut reporter une erreur classifiée dans l'état global.
- L'état applicatif conserve la dernière erreur utilisateur pour affichage GUI.

---

## 8. Extension Sprint 14 — Recherche et filtres bibliothèque

### 8.1 Recherche multi-critères

La bibliothèque locale expose une recherche filtrable avec les critères :

- texte libre (`query`) sur `file_name`, `title`, `series` (insensible à la casse)
- format d'archive (`archive_type`)
- année d'indexation (`year`)

### 8.2 Tri déterministe

Le résultat peut être trié de manière explicite via :

- `sort_by = file_name` ou `indexed_at`
- `descending = true | false`

En cas d'égalité, l'ordre secondaire est `archive_path ASC` afin de garantir
un résultat stable entre deux exécutions.

### 8.3 Critères d'acceptation Sprint 14

- Les filtres `query`, `archive_type`, `year` sont combinables.
- Le tri ascendant/descendant est reproductible.
- La recherche via `LibraryService` délègue au repository sans dupliquer la logique SQL.

---

## 9. Extension Sprint 15 — Jobs en arrière-plan

### 9.1 Contrat de file de jobs

L'application expose une file de jobs séquentielle avec états explicites :

- `pending`
- `running`
- `done`
- `error`
- `cancelled`

Chaque job expose un snapshot contenant : identifiant, nom, progression,
résultat éventuel et erreur éventuelle.

### 9.2 Branches métier minimales

`AppState` permet de planifier :

- un scan de bibliothèque
- un job de conversion
- un job d'enrichissement

L'exécution du prochain job est déclenchée par la couche GUI via un adaptateur
dédié (`JobManager`).

### 9.3 Critères d'acceptation Sprint 15

- Un job nouvellement planifié est `pending` avec progression `0`.
- Un job exécuté correctement passe à `done` avec progression finale `100`.
- Un job annulé avant exécution reste non exécuté et passe à `cancelled`.
- Un job en exception passe à `error` avec conservation du message technique.

---

## 10. Extension Sprint 16 — Miniatures et cache intelligent

### 10.1 Contrat du cache de miniatures

Le cache de miniatures persiste les rendus JPEG et applique :

- `miss` si entrée absente
- `hit` si entrée valide
- invalidation si le `mtime` du fichier source a changé
- éviction LRU si la capacité maximale est dépassée

### 10.2 Instrumentation performance

Le système expose :

- ratio de hit cache (`hit_ratio`)
- compteur de générations de miniatures
- temps total et temps moyen de génération

### 10.3 Critères d'acceptation Sprint 16

- Le cache renvoie `None` sur miss, puis la miniature après `store`.
- Une modification source invalide l'entrée cache.
- L'éviction retire l'entrée la moins récemment utilisée.
- Les métriques de perf sont accessibles côté grille (`ThumbnailGrid`).
