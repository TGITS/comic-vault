# Guide d'utilisation — Comic Vault

Ce document décrit l'utilisation courante de l'application, les flux
principaux déjà disponibles et la préparation fonctionnelle du Sprint 5.

---

## 1. Prérequis

- Python >= 3.12
- `uv` installé (`pip install uv` ou https://docs.astral.sh/uv/)
- Pour les archives CBR : binaire `unrar` présent dans le PATH système

---

## 2. Installation et démarrage

### 2.1 Installation

```bash
git clone <repo-url>
cd comic-vault
uv sync
```

### 2.2 Lancer l'application

```bash
uv run python main.py
```

### 2.3 Exécuter les tests

```bash
uv run pytest comic_vault/tests/unit comic_vault/tests/integration -v
```

---

## 3. Parcours utilisateur disponible (Sprint 4)

### 3.1 Ouvrir un comic

1. Démarrer l'application.
2. Utiliser le menu d'ouverture de fichier.
3. Sélectionner une archive `.cbz`, `.cb7` ou `.cbr`.
4. L'application charge l'archive, lit les métadonnées, puis affiche la première page.

### 3.2 Navigation entre les pages

- Raccourci `right` / `->` : page suivante
- Raccourci `left` / `<-` : page précédente
- Raccourci `escape` : fermeture du comic courant et reset de l'état

La navigation est bornée automatiquement entre la première et la dernière page.

### 3.3 Métadonnées en lecture

Lors de l'ouverture d'une archive, `ComicInfo.xml` est lu s'il existe.
Si le fichier est absent ou invalide, l'application continue sans interrompre la lecture.

---

## 4. Flux interne simplifié

### 4.1 Ouverture

1. Le widget de sélection transmet un chemin.
2. `AppState.open_archive()` choisit le lecteur via la factory `open_archive()`.
3. Le lecteur de format (`CbzArchive`, `Cb7Archive`, `CbrArchive`) ouvre l'archive.
4. L'état global est mis à jour (archive courante, page courante, métadonnées).

### 4.2 Affichage d'une page

1. `ReaderWindow.show_page(index)` lit les bytes de page.
2. Les bytes sont convertis en texture interne.
3. L'index courant est mis à jour dans `AppState`.

---

## 5. Dépannage rapide

### 5.1 Erreur à l'ouverture d'un CBR

- Symptomatique : erreur de dépendance à l'ouverture
- Cause probable : `unrar` absent du PATH
- Action : installer `unrar`, puis relancer l'application

### 5.2 Archive invalide ou corrompue

- Symptomatique : message d'erreur à l'ouverture
- Action : vérifier l'intégrité du fichier ou réexporter l'archive

### 5.3 Vérification qualité locale

```bash
uv run ruff check comic_vault main.py
uv run mypy --strict comic_vault main.py
uv run pytest comic_vault/tests/unit comic_vault/tests/integration -v
```

---

## 6. Parcours Sprint 5 (implémenté)

Objectif Sprint 5 : finaliser la gestion et l'édition via GUI.

### 6.1 Éditer les métadonnées d'un CBZ

1. Ouvrir une archive `.cbz`.
2. Ouvrir l'éditeur de métadonnées.
3. Modifier les champs (titre, série, numéro, auteur, résumé).
4. Sauvegarder : les données sont persistées dans `ComicInfo.xml`.

Notes:
- La sauvegarde est limitée aux fichiers CBZ.
- En cas d'annulation, l'éditeur restaure l'état courant des métadonnées.

### 6.2 Inspecter le contenu d'une archive

1. Ouvrir une archive.
2. Lancer l'inspection de contenu.
3. Consulter, pour chaque page, les propriétés suivantes : format, dimensions, taille binaire.

### 6.3 Créer un CBZ depuis un dossier

1. Choisir un dossier source contenant les images.
2. Choisir le fichier destination `.cbz`.
3. Lancer la création.

Comportement garanti:
- Les images sont triées alphanumériquement avant écriture.
- Une erreur explicite est levée si le dossier est invalide ou vide.

### 6.4 Convertir une archive en lot

1. Ouvrir une archive source.
2. Choisir un format cible (`JPEG`, `PNG`, `WEBP`) et une qualité.
3. Lancer la conversion.
4. Suivre la progression page par page.
5. Récupérer la nouvelle archive CBZ en sortie.

Comportement garanti:
- Le callback de progression est tracé sur toute la conversion.
- Les métadonnées existantes sont conservées dans l'archive de sortie.

---

## 7. Historique de maturité

- Sprint 1 : lecteurs d'archives + métadonnées
- Sprint 2 : opérations image
- Sprint 3 : écriture/mise à jour CBZ
- Sprint 4 : base GUI lecture + navigation clavier
- Sprint 5 : édition métadonnées, inspection archive, création CBZ, conversion en lot

---

## 8. Sprint 6 — Bibliothèque locale (implémenté)

Objectif Sprint 6 : démarrer une bibliothèque locale avec index SQLite.

### 8.1 Périmètre visé

1. Scanner un répertoire et détecter les archives supportées (`.cbz`, `.cb7`, `.cbr`).
2. Indexer les résultats dans une base SQLite locale.
3. Lister la bibliothèque de façon stable (ordre déterministe).

### 8.2 Parcours utilisateur Sprint 6

1. Choisir un répertoire racine de comics.
2. Lancer un scan de bibliothèque locale.
3. Le scan détecte uniquement les archives supportées (`.cbz`, `.cb7`, `.cbr`).
4. Les résultats sont indexés dans une base SQLite locale.
5. La liste des entrées est restituée dans un ordre stable pour l'affichage GUI.

### 8.3 Comportements garantis

- Un répertoire invalide déclenche une erreur explicite.
- Le scan applique un tri déterministe sur les archives détectées.
- L'index SQLite supporte l'upsert et la lecture ordonnée des entrées.

### 8.4 Validation Sprint 6

- Tests core bibliothèque (`test_library_sprint6.py`) validés.
- Tests intégration GUI bibliothèque (`test_gui_sprint6.py`) validés.

---

## 9. Sprint 7 — Enrichissement ComicVine (implémenté)

Objectif Sprint 7 : compléter les métadonnées manquantes via recherche ComicVine.

### 9.1 Parcours utilisateur Sprint 7

1. Ouvrir une archive contenant des métadonnées incomplètes.
2. Ouvrir l'éditeur de métadonnées.
3. Saisir une requête de recherche (titre/série/numéro).
4. Lancer l'enrichissement ComicVine.
5. Vérifier les champs proposés, puis sauvegarder si nécessaire.

### 9.2 Règle de fusion

- Les champs déjà saisis localement restent prioritaires.
- Les champs absents sont complétés depuis la réponse ComicVine.
- Si aucune issue n'est trouvée, les métadonnées locales restent inchangées.

### 9.3 Validation Sprint 7

- Tests d'enrichissement core (`test_metadata_enrichment_sprint7.py`) validés.
- Cas GUI d'intégration éditeur validé dans le même fichier de tests.

---

## 10. Sprint 8 — Mode immersif double-page (implémenté)

Objectif Sprint 8 : améliorer le confort de lecture avec un mode immersif et un
mode double-page pilotables au clavier.

### 10.1 Activation des modes

1. Ouvrir une archive comme d'habitude.
2. Appuyer sur `f` pour activer/désactiver le plein écran immersif.
3. Appuyer sur `d` pour activer/désactiver l'affichage double-page.

### 10.2 Navigation en double-page

- En mode simple : navigation normale page par page.
- En mode double-page : la navigation avance/recule de 2 pages.
- Si la dernière page n'a pas de paire, l'affichage retombe automatiquement sur
	une seule page visible.

### 10.3 Validation Sprint 8

- Tests GUI Sprint 8 (`test_gui_sprint8.py`) validés :
	- toggle plein écran
	- toggle double-page
	- calcul des pages visibles
	- pas de navigation adaptatif

---

## 11. Sprint 9 — Glisser-déposer (implémenté)

Objectif Sprint 9 : ouvrir un comic directement depuis un drop de fichiers.

### 11.1 Parcours utilisateur Sprint 9

1. Glisser un ou plusieurs fichiers vers la zone de drop de la fenêtre principale.
2. L'application filtre les chemins selon les extensions supportées.
3. Le premier fichier valide (`.cbz`, `.cb7`, `.cbr`) est ouvert.

### 11.2 Règles de sélection

- Si plusieurs fichiers sont droppés, l'ordre d'entrée est conservé.
- Le premier fichier supporté est sélectionné et ouvert.
- Les fichiers non supportés sont ignorés.
- Si aucun fichier valide n'est présent, aucune ouverture n'est déclenchée.

### 11.3 Validation Sprint 9

- Tests GUI Sprint 9 (`test_gui_sprint9.py`) validés :
	- parsing d'un payload drop simple
	- parsing et filtrage d'un payload multi-fichiers
	- délégation `drop -> open_archive` sur le premier fichier valide
	- comportement neutre sans fichier supporté

---

## 12. Sprint 10 — Export CB7 ↔ CBZ (implémenté)

Objectif Sprint 10 : convertir les archives entre formats `CB7` et `CBZ`
sans perte de pages ni de métadonnées.

### 12.1 Parcours utilisateur Sprint 10

1. Choisir une archive source (`.cb7` ou `.cbz`).
2. Choisir une destination avec extension cible (`.cbz` ou `.cb7`).
3. Lancer la conversion.
4. Ouvrir l'archive produite pour vérifier pages et métadonnées.

### 12.2 Règles de conversion

- Les pages sont réécrites dans le même ordre de lecture.
- `ComicInfo.xml` est conservé quand présent.
- La conversion échoue si le fichier destination existe déjà.
- Seules les extensions de destination `.cbz` et `.cb7` sont acceptées.

### 12.3 Validation Sprint 10

- Tests de conversion (`test_archive_conversion_sprint10.py`) validés :
	- conversion `CBZ -> CB7`
	- conversion `CB7 -> CBZ`
	- rejet extension destination non supportée
	- rejet destination déjà existante

---

## 13. Sprint 11 — Thèmes visuels clair/sombre (implémenté)

Objectif Sprint 11 : permettre une bascule rapide entre thème sombre et clair.

### 13.1 Parcours utilisateur Sprint 11

1. Ouvrir l'application.
2. Appuyer sur `t` pour basculer du thème `dark` vers `light`.
3. Appuyer à nouveau sur `t` pour revenir au thème `dark`.

### 13.2 Règles de thème

- Le thème par défaut est `dark`.
- Les thèmes supportés sont strictement `dark` et `light`.
- Une valeur invalide est rejetée avec une erreur explicite.
- La palette active est exposée par `get_theme_palette()`.

### 13.3 Validation Sprint 11

- Tests thème (`test_gui_sprint11.py`) validés :
	- thème par défaut
	- définition explicite de thème
	- rejet des thèmes invalides
	- bascule via API et via raccourci `t`
	- changement de palette selon le thème actif

---

## 14. Sprint 12 — Préférences persistantes + rendu réel des thèmes (implémenté)

Objectif Sprint 12 : restaurer l'état utilisateur au démarrage et exposer un
rendu de thème robuste côté GUI.

### 14.1 Parcours utilisateur Sprint 12

1. Lancer l'application.
2. Le thème et les préférences de lecture sont chargés automatiquement.
3. Naviguer dans la lecture avec l'état restauré (thème, mode double-page, page).

### 14.2 Règles de persistance

- Si aucun fichier de préférences n'existe, l'application utilise des valeurs
  par défaut stables.
- Les préférences existantes sont migrées si elles proviennent d'un schéma
  legacy.
- Les valeurs invalides sont rejetées de manière explicite.

### 14.3 Règles de rendu thème

- Les tokens critiques de rendu (`window_background`, `text_primary`, `accent`)
  sont toujours disponibles.
- Si une palette active est incomplète, les tokens manquants basculent
  automatiquement sur la palette `dark`.

### 14.4 Validation Sprint 12

- Tests préférences (`test_preferences_sprint12.py`) validés :
	- valeurs par défaut
	- roundtrip sauvegarde/chargement
	- migration payload legacy
	- rejet des valeurs invalides
- Tests GUI thème (`test_gui_sprint12.py`) validés :
	- tokens thème `dark` et `light`
	- restauration du thème au redémarrage simulé
	- fallback de palette incomplète

---

## 15. Sprint 13 — Gestion d'erreurs orientée utilisateur (implémenté)

Objectif Sprint 13 : rendre les erreurs lisibles, actionnables et traçables
dans l'état global de l'application.

### 15.1 Parcours utilisateur Sprint 13

1. Une opération échoue (ouverture, conversion, dépendance manquante, etc.).
2. L'erreur est classifiée en catégorie métier.
3. Un message clair et une action recommandée sont exposés côté UI.

### 15.2 Règles de classification

- `DependencyError` -> dépendance manquante
- `UnsupportedFormatError` -> format non supporté
- `ArchiveError` -> archive invalide/corrompue
- `FileExistsError` -> conflit de fichier
- tout autre cas -> erreur inconnue

### 15.3 Validation Sprint 13

- Tests pipeline erreur (`test_gui_error_dialogs_sprint13.py`) validés :
	- mapping exception -> catégorie
	- présence message/action/détail technique
	- propagation de l'erreur classifiée dans `AppState` via `MainWindow`

---

## 16. Sprint 14 — Recherche et filtres bibliothèque (implémenté)

Objectif Sprint 14 : accélérer la navigation de bibliothèque via une recherche
multi-critères et un tri stable.

### 16.1 Parcours utilisateur Sprint 14

1. Scanner/charger une bibliothèque locale existante.
2. Saisir un texte de recherche (titre, série ou nom de fichier).
3. Filtrer éventuellement par format (`cbz`, `cb7`, `cbr`).
4. Filtrer éventuellement par année d'indexation.
5. Choisir un tri (`file_name` ou `indexed_at`) et une direction.
6. Obtenir une liste stable et déterministe.

### 16.2 Règles de recherche

- La recherche texte est insensible à la casse.
- Les filtres peuvent être combinés sans dépendance d'ordre.
- Le format est normalisé (avec ou sans point).
- En cas d'égalité de tri, `archive_path` sert de clé secondaire stable.

### 16.3 Validation Sprint 14

- Tests recherche (`test_library_search_sprint14.py`) validés :
	- filtre format
	- filtre combiné texte + année
	- tri par nom et date (asc/desc)
	- délégation `LibraryService -> LibraryRepository`

---

## 17. Sprint 15 — Jobs en arrière-plan (implémenté)

Objectif Sprint 15 : planifier et exécuter les tâches longues dans une file
pilotable sans bloquer l'interface.

### 17.1 Parcours utilisateur Sprint 15

1. Déclencher une action longue (scan, conversion, enrichissement).
2. L'action est planifiée en file avec statut `pending`.
3. L'UI exécute les jobs un par un via le manager.
4. La progression et l'état final sont consultables (`done`, `error`, `cancelled`).

### 17.2 Comportements garantis

- Annulation possible d'un job en attente avant exécution.
- Progression bornée entre `0` et `100`.
- Capture du message d'erreur technique si l'exécution échoue.
- Scan bibliothèque planifié met à jour l'état partagé une fois exécuté.

### 17.3 Validation Sprint 15

- Tests job queue (`test_job_queue_sprint15.py`) validés :
	- enfilement et statut initial
	- exécution + progression + résultat
	- annulation avant exécution
	- état d'erreur avec exception
	- branchement AppState sur scan/convert/enrich

---

## 18. Sprint 16 — Miniatures et cache intelligent (implémenté)

Objectif Sprint 16 : accélérer l'affichage bibliothèque avec un cache local
de miniatures et une instrumentation de performance.

### 18.1 Parcours utilisateur Sprint 16

1. Ouvrir la bibliothèque locale.
2. La grille demande une miniature d'entrée.
3. Si cache valide: utilisation immédiate (`hit`).
4. Sinon: génération puis stockage (`miss`).
5. Si source modifiée: invalidation automatique et régénération.

### 18.2 Comportements garantis

- Éviction LRU quand la capacité du cache est atteinte.
- Invalidation basée sur le `mtime` source.
- Mesure de perf accessible : ratio de hit, nombre de générations,
  temps total et moyen de génération.

### 18.3 Validation Sprint 16

- Tests cache (`test_thumbnail_cache_sprint16.py`) validés :
	- miss/hit
	- invalidation mtime
	- éviction LRU
	- hit ratio
	- métriques de génération côté grille
