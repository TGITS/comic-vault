# Roadmap — Comic Vault

> Dernière mise à jour : 2026-07-12

---

## Cadre de réalisation (TDD obligatoire)

Chaque fonctionnalité de cette roadmap doit suivre l'ordre strict suivant :

1. Écrire les tests en premier (spécification opérationnelle)
2. Exécuter les tests et constater l'échec attendu (RED)
3. Implémenter le minimum de code pour passer les tests (GREEN)
4. Refactorer sans casser les tests (REFACTOR)
5. Valider qualité globale (`pytest`, `ruff`, `mypy`)

> Aucune tâche n'est considérée terminée sans preuve du cycle RED -> GREEN -> REFACTOR.

---

## Sprint 0 — Documentation & Structure ✅

**Objectif** : Poser les bases documentaires et le squelette de code avant d'écrire la moindre logique.

- [x] Spécifications fonctionnelles (`docs/SPEC.md`)
- [x] Architecture technique (`docs/ARCHITECTURE.md`)
- [x] Roadmap (`docs/ROADMAP.md`)
- [x] `README.md` mis à jour
- [x] Renommage du package : `comic-vault/` → `comic_vault/` (compatibilité Python)
- [x] Squelette de code : `core/`, `gui/`, `tests/` avec docstrings et interfaces

---

## Sprint 1 — Core : Lecture d'archives 🔲

**Objectif** : Implémenter la couche de lecture des archives, sans GUI.

### Sprint 1 prêt exécution — Ordre des tickets (TDD)

#### Ticket S1-T01 — Métadonnées XML : spécification par tests

- [x] Écrire/compléter les tests dans `comic_vault/tests/unit/test_metadata.py` pour :
	- valeurs par défaut
	- parsing XML valide
	- XML malformé -> `ValueError`
	- roundtrip `ComicInfo -> XML -> ComicInfo`
- [x] Lancer RED (échec attendu) :
	- `uv run pytest comic_vault/tests/unit/test_metadata.py -v`
- [x] Implémenter le minimum dans `comic_vault/core/metadata.py` :
	- `from_xml_string()`
	- `to_xml_string()`
- [x] Lancer GREEN :
	- `uv run pytest comic_vault/tests/unit/test_metadata.py -v`
- [x] REFACTOR + garde-fous :
	- `uv run ruff check comic_vault/core/metadata.py comic_vault/tests/unit/test_metadata.py`
	- `uv run mypy --strict comic_vault/core/metadata.py`

**Definition of Done S1-T01**
- Tous les tests de `test_metadata.py` passent.
- Le XML produit inclut uniquement les champs renseignés.
- Les erreurs de parsing sont explicites (`ValueError`).

#### Ticket S1-T02 — Fixtures CBZ minimales

- [x] Créer les fixtures dans `comic_vault/tests/fixtures/` :
	- `minimal.cbz` (2 images + `ComicInfo.xml`)
	- `no_metadata.cbz` (2 images sans `ComicInfo.xml`)
- [x] Ajouter/mettre à jour les tests qui utilisent ces fixtures dans :
	- `comic_vault/tests/unit/test_archive.py`
- [x] Lancer RED (échec attendu) :
	- `uv run pytest comic_vault/tests/unit/test_archive.py -v`

**Definition of Done S1-T02**
- Les fixtures sont versionnées et stables.
- Les tests pointent vers des chemins de fixtures robustes (via `Path`).

#### Ticket S1-T03 — Lecture CBZ

- [x] Implémenter `CbzArchive` dans `comic_vault/core/formats/cbz.py` :
	- `open()`
	- `close()`
	- `list_pages()` (tri alphanumérique, filtrage images)
	- `get_page(index)`
	- `get_metadata()`
- [x] Lancer GREEN :
	- `uv run pytest comic_vault/tests/unit/test_archive.py -v`

**Definition of Done S1-T03**
- Les tests CBZ passent.
- `page_count` reflète bien le nombre d'images valides.
- `get_metadata()` retourne `None` si `ComicInfo.xml` absent.

#### Ticket S1-T04 — Factory et contrat Archive

- [x] Finaliser `Archive` + `open_archive(path)` dans `comic_vault/core/archive.py`.
- [x] Couvrir le dispatch extension (`.cbz`, `.cbr`, `.cb7`) et le cas non supporté.
- [x] Lancer GREEN :
	- `uv run pytest comic_vault/tests/unit/test_archive.py -v`

**Definition of Done S1-T04**
- `UnsupportedFormatError` levée sur extension inconnue.
- Le dispatch est insensible à la casse (`.CBZ` accepté).

#### Ticket S1-T05 — Lecture CB7

- [x] Ajouter dépendance :
	- `uv add py7zr`
- [x] Écrire/activer tests CB7 dans `comic_vault/tests/unit/test_archive.py`.
- [x] Lancer RED :
	- `uv run pytest comic_vault/tests/unit/test_archive.py -v -k cb7`
- [x] Implémenter `Cb7Archive` dans `comic_vault/core/formats/cb7.py`.
- [x] Lancer GREEN :
	- `uv run pytest comic_vault/tests/unit/test_archive.py -v -k cb7`

**Definition of Done S1-T05**
- Tests CB7 passants.
- Messages d'erreur propres si archive invalide.

#### Ticket S1-T06 — Lecture CBR (dégradé accepté)

- [x] Ajouter dépendance :
	- `uv add rarfile`
- [x] Écrire/activer tests CBR dans `comic_vault/tests/unit/test_archive.py`.
- [x] Lancer RED :
	- `uv run pytest comic_vault/tests/unit/test_archive.py -v -k cbr`
- [x] Implémenter `CbrArchive` dans `comic_vault/core/formats/cbr.py`.
- [x] Gérer explicitement l'absence de `unrar` via `DependencyError`.
- [x] Lancer GREEN :
	- `uv run pytest comic_vault/tests/unit/test_archive.py -v -k cbr`

**Definition of Done S1-T06**
- Tests CBR passants dans un environnement avec `unrar`.
- En environnement sans `unrar`, comportement contrôlé et testé (erreur explicite).

### Checklist finale Sprint 1

- [x] Exécuter tous les tests unitaires :
	- `uv run pytest comic_vault/tests/unit/ -v`
- [x] Vérifier le typage :
	- `uv run mypy --strict comic_vault/core comic_vault/gui`
- [x] Vérifier lint + format :
	- `uv run ruff check .`
	- `uv run ruff format .`

**Critère de complétion Sprint 1**
- Preuve RED -> GREEN -> REFACTOR documentée par ticket S1-T01 à S1-T06.
- Tous les tests unitaires Sprint 1 passent.
- `mypy --strict` passe.
- `ruff check` passe.

---

## Sprint 2 — Core : Opérations sur les images 🔲

**Objectif** : Module Pillow pour transformer les images des archives.

- [x] Écrire les tests d'abord dans `tests/unit/test_image_ops.py`
- [x] Vérifier RED sur les cas de conversion, redimensionnement, miniatures, erreurs
- [x] Implémenter `image_ops.convert_format()`
- [x] Implémenter `image_ops.resize()`
- [x] Implémenter `image_ops.generate_thumbnail()`
- [x] Implémenter `image_ops.batch_convert()`
- [x] Refactor du module `core/image_ops.py` sans régression

**Critère de complétion** :
- Preuve RED -> GREEN -> REFACTOR
- Tests unitaires du module image_ops passent
- `mypy --strict` passe
- `ruff check` passe

---

## Sprint 3 — Core : Création et modification d'archives 🔲

**Objectif** : Écrire des archives CBZ depuis des images ou modifier une archive existante.

- [x] Écrire d'abord les tests d'intégration roundtrip (`tests/integration/test_cbz_roundtrip.py`)
- [x] Vérifier RED sur création, lecture, ordre des pages, mise à jour metadata
- [x] Implémenter `ComicInfo.to_xml_string()` et `to_xml_file()`
- [x] Implémenter `CbzWriter.create(images, metadata, dest)`
- [x] Implémenter `CbzWriter.update_metadata(archive_path, metadata)`
- [x] Refactor des writers et sérialisation XML sans régression

**Critère de complétion** :
- Preuve RED -> GREEN -> REFACTOR
- Test roundtrip passe
- `mypy --strict` passe
- `ruff check` passe

---

## Sprint 4 — GUI : Visionneuse 🔲

**Objectif** : Interface de lecture de comics avec DearPyGui.

- [x] Écrire d'abord les tests de comportement (unitaires et/ou intégration ciblée)
- [x] Vérifier RED sur ouverture, navigation, affichage page, raccourcis clavier
- [x] Implémenter `gui/app.py` (init DearPyGui, boucle principale, `AppState`)
- [x] Implémenter `gui/windows/main_window.py` (layout, menu)
- [x] Implémenter `gui/widgets/file_browser.py`
- [x] Implémenter `gui/widgets/image_viewer.py`
- [x] Implémenter `gui/widgets/page_navigator.py`
- [x] Implémenter `gui/windows/reader_window.py`
- [x] Ajouter raccourcis clavier : `←` / `→` / `Échap`
- [x] Refactor GUI sans régression fonctionnelle

**Critère de complétion** :
- Preuve RED -> GREEN -> REFACTOR
- Ouvrir un CBZ et naviguer dans ses pages fonctionne
- `mypy --strict` passe
- `ruff check` passe

---

## Sprint 5 — GUI : Gestion & édition ✅

**Objectif** : Fonctionnalités d'édition et de maintenance des archives.

- [x] Écrire d'abord les tests de scénarios UC-03 à UC-06
- [x] Vérifier RED sur édition metadata, inspection, création archive, conversion en lot
- [x] Implémenter `gui/windows/metadata_editor.py`
- [x] Implémenter panneau d'inspection de contenu (pages + propriétés)
- [x] Implémenter assistant de création d'archive
- [x] Implémenter interface de conversion en lot avec progression
- [x] Mettre à jour `CODE_EXPLANATION.md` avant validation finale
- [x] Mettre à jour `WALKTHROUGH.md` avec les cas d'usage finaux
- [x] Refactor final sans régression

**Critère de complétion** :
- Preuve RED -> GREEN -> REFACTOR
- UC-03, UC-04, UC-05, UC-06 de la SPEC couverts
- `mypy --strict` passe
- `ruff check` passe

---

## Sprint 6 — Bibliothèque locale : catalogage & index SQLite ✅

**Objectif** : Démarrer le backlog post v1.0 avec une base de bibliothèque locale testable.

- [x] Écrire d'abord les tests de bibliothèque locale (scan + index SQLite)
- [x] Vérifier RED sur import du module et comportements attendus
- [x] Implémenter `core/library.py` (modèle d'entrée + service de scan)
- [x] Implémenter index SQLite minimal (insert/upsert/list)
- [x] Ajouter intégration GUI de base (point d'entrée bibliothèque)
- [x] Mettre à jour `CODE_EXPLANATION.md` avec architecture Sprint 6
- [x] Mettre à jour `WALKTHROUGH.md` avec parcours utilisateur Sprint 6
- [x] Refactor final sans régression

**Critère de complétion** :
- Preuve RED -> GREEN -> REFACTOR
- Scan de répertoire des archives supportées (`.cbz`, `.cb7`, `.cbr`)
- Index SQLite persistant avec listing stable
- `mypy --strict` passe
- `ruff check` passe

---

## Sprint 7 — Enrichissement métadonnées ComicVine ✅

**Objectif** : Enrichir les métadonnées locales via une recherche ComicVine sans écraser les champs saisis manuellement.

- [x] Écrire d'abord les tests d'enrichissement (`test_metadata_enrichment_sprint7.py`)
- [x] Vérifier RED sur module d'enrichissement manquant
- [x] Implémenter client ComicVine minimal (`core/comicvine.py`)
- [x] Implémenter service de fusion (`core/metadata_enrichment.py`)
- [x] Ajouter intégration GUI minimale dans `metadata_editor.py`
- [x] Valider la fusion non destructive des champs locaux
- [x] Refactor final sans régression

**Critère de complétion** :
- Preuve RED -> GREEN -> REFACTOR
- Les champs déjà saisis localement restent prioritaires
- Les champs manquants sont enrichis depuis ComicVine
- `mypy --strict` passe
- `ruff check` passe

---

## Sprint 8 — Mode immersif plein écran + double-page ✅

**Objectif** : Ajouter un mode de lecture immersif avec affichage double-page et navigation adaptée.

- [x] Écrire d'abord les tests GUI Sprint 8 (`test_gui_sprint8.py`)
- [x] Vérifier RED sur toggles fullscreen/double-page et navigation en spread
- [x] Étendre `AppState` avec états `is_fullscreen_mode` et `is_double_page_mode`
- [x] Ajouter les raccourcis `f` (plein écran) et `d` (double-page)
- [x] Adapter la navigation reader avec pas dynamique (1 vs 2 pages)
- [x] Exposer les pages visibles via `ReaderWindow.get_visible_page_indexes()`
- [x] Refactor final sans régression

**Critère de complétion** :
- Preuve RED -> GREEN -> REFACTOR
- Le mode double-page affiche la paire de pages attendue
- La navigation suivante/précédente suit le pas du mode actif
- `mypy --strict` passe
- `ruff check` passe

---

## Sprint 9 — Support glisser-déposer de fichiers ✅

**Objectif** : Permettre l'ouverture d'archives comics via glisser-déposer avec filtrage robuste.

- [x] Écrire d'abord les tests GUI Sprint 9 (`test_gui_sprint9.py`)
- [x] Vérifier RED sur API de parsing drop et callback de drop manquants
- [x] Ajouter `FileBrowser.parse_drop_paths()` pour normaliser/filtrer les chemins
- [x] Ajouter `MainWindow._on_drop_files()` pour ouvrir le premier fichier supporté
- [x] Gérer les payloads invalides et extensions non supportées
- [x] Refactor final sans régression

**Critère de complétion** :
- Preuve RED -> GREEN -> REFACTOR
- Le drop multi-fichiers sélectionne le premier format supporté (`.cbz`, `.cb7`, `.cbr`)
- Aucun effet de bord si aucun fichier valide n'est fourni
- `mypy --strict` passe
- `ruff check` passe

---

## Sprint 10 — Export CB7 ↔ CBZ ✅

**Objectif** : Ajouter un service de conversion bidirectionnelle entre CB7 et CBZ.

- [x] Écrire d'abord les tests Sprint 10 (`test_archive_conversion_sprint10.py`)
- [x] Vérifier RED sur module de conversion absent
- [x] Implémenter `core/archive_conversion.py` (`convert_archive`)
- [x] Ajouter un writer CB7 (`Cb7Writer.create`)
- [x] Conserver pages + métadonnées lors des conversions
- [x] Gérer erreurs d'export (destination existante, extension non supportée)
- [x] Refactor final sans régression

**Critère de complétion** :
- Preuve RED -> GREEN -> REFACTOR
- Conversion `CBZ -> CB7` et `CB7 -> CBZ` validée
- Les métadonnées `ComicInfo.xml` sont conservées
- `mypy --strict` passe
- `ruff check` passe

---

## Sprint 11 — Thèmes visuels clair/sombre ✅

**Objectif** : Ajouter un système de thèmes visuels cohérent (clair/sombre) pilotable au clavier.

- [x] Écrire d'abord les tests Sprint 11 (`test_gui_sprint11.py`)
- [x] Vérifier RED sur état thème et APIs manquantes
- [x] Étendre `AppState` avec `current_theme`
- [x] Ajouter `set_theme()`, `toggle_theme()` et `get_theme_palette()`
- [x] Ajouter le raccourci clavier `t` dans `MainWindow`
- [x] Valider la palette active selon le thème
- [x] Refactor final sans régression

**Critère de complétion** :
- Preuve RED -> GREEN -> REFACTOR
- Le thème bascule correctement entre `dark` et `light`
- Une valeur de thème invalide est rejetée explicitement
- `mypy --strict` passe
- `ruff check` passe

---

## Sprint 12 — Rendu réel des thèmes + préférences persistantes ✅

**Objectif** : appliquer effectivement les palettes de thème dans l'UI et persister les préférences utilisateur.

### Sprint 12 prêt exécution — Ordre des sous-tickets (TDD)

#### Ticket S12-T01 — Préparer la spécification test des préférences (RED)

- [x] Créer `comic_vault/tests/unit/test_preferences_sprint12.py` avec les cas :
	- chargement par défaut si fichier absent
	- roundtrip sérialisation/désérialisation
	- migration d'une version de config legacy
	- rejet des valeurs invalides (thème inconnu, index page négatif)
- [x] Exécuter RED :
	- `uv run pytest comic_vault/tests/unit/test_preferences_sprint12.py -v`

**Preuve attendue S12-T01**
- Échec explicite des nouveaux tests avant implémentation (`ModuleNotFoundError` ou assertions en échec).

#### Ticket S12-T02 — Implémenter le stockage de préférences (GREEN)

- [x] Créer `comic_vault/core/preferences.py` avec :
	- modèle de préférences versionné
	- `load_preferences(path)`
	- `save_preferences(path, preferences)`
	- migration `schema_version`
- [x] Brancher dans `main.py` pour charger les préférences au démarrage.
- [x] Brancher dans `comic_vault/gui/app.py` pour conserver l'état courant (thème, mode lecture, dernier chemin, dernière page).
- [x] Exécuter GREEN :
	- `uv run pytest comic_vault/tests/unit/test_preferences_sprint12.py -v`

**Preuve attendue S12-T02**
- Tous les tests de `test_preferences_sprint12.py` passent.

#### Ticket S12-T03 — Spécifier le rendu réel des thèmes (RED)

- [x] Créer `comic_vault/tests/unit/test_gui_sprint12.py` avec les cas :
	- application de palette `dark` sur composants principaux
	- application de palette `light` sur composants principaux
	- persistance du thème après redémarrage simulé
	- fallback propre si palette incomplète
- [x] Exécuter RED :
	- `uv run pytest comic_vault/tests/unit/test_gui_sprint12.py -v`

**Preuve attendue S12-T03**
- Échec explicite des tests GUI tant que le rendu réel n'est pas câblé.

#### Ticket S12-T04 — Implémenter le rendu réel des thèmes (GREEN)

- [x] Étendre la couche GUI pour appliquer effectivement les couleurs de thème (pas uniquement l'état) :
	- `comic_vault/gui/windows/main_window.py`
	- `comic_vault/gui/windows/reader_window.py`
	- widgets GUI concernés
- [x] Garantir que le changement de thème met à jour la vue active.
- [x] Exécuter GREEN :
	- `uv run pytest comic_vault/tests/unit/test_gui_sprint12.py -v`

**Preuve attendue S12-T04**
- Tous les tests de `test_gui_sprint12.py` passent.

#### Ticket S12-T05 — REFACTOR technique + qualité

- [x] Factoriser un gestionnaire de thème/préférences sans changer le comportement.
- [x] Vérifier lint/typage/tests Sprint 12 :
	- `uv run ruff check comic_vault main.py`
	- `uv run mypy --strict comic_vault main.py`
	- `uv run pytest comic_vault/tests/unit/test_preferences_sprint12.py comic_vault/tests/unit/test_gui_sprint12.py -v`

**Preuve attendue S12-T05**
- Les contrôles `ruff`, `mypy --strict` et tests Sprint 12 sont passants.

#### Ticket S12-T06 — Synchronisation documentaire de sprint

- [x] Mettre à jour `docs/SPEC.md` (exigences fonctionnelles Sprint 12).
- [x] Mettre à jour `docs/ARCHITECTURE.md` (flux de persistance + rendu thème).
- [x] Mettre à jour `docs/WALKTHROUGH.md` (parcours utilisateur sur thème + reprise session).
- [x] Mettre à jour `docs/CODE_EXPLANATION.md` (diagrammes classes/séquences/activité Sprint 12).
- [x] Mettre à jour `docs/ROADMAP.md` (cocher avancement réel des sous-tickets S12).

**Preuve attendue S12-T06**
- Les 5 documents sont alignés avec l'implémentation finale de Sprint 12.

### Checklist finale Sprint 12

- [x] Validation ciblée Sprint 12 :
	- `uv run pytest comic_vault/tests/unit/test_preferences_sprint12.py comic_vault/tests/unit/test_gui_sprint12.py -v`
- [x] Validation qualité projet :
	- `uv run ruff check comic_vault main.py`
	- `uv run mypy --strict comic_vault main.py`
- [x] Non-régression globale :
	- `uv run pytest comic_vault/tests/unit comic_vault/tests/integration -v`

**Critère de complétion Sprint 12**
- Preuve RED -> GREEN -> REFACTOR documentée sur chaque sous-ticket S12-T01 à S12-T06.
- Préférences restaurées au redémarrage (thème, mode de lecture, dernier contexte).
- Rendu visuel des thèmes effectivement appliqué dans l'interface.

---

## Sprint 13 — Gestion d'erreurs orientée utilisateur ✅

**Objectif** : rendre les erreurs actionnables (message clair + action recommandée).

### Ticket S13-T01 — Tests RED pipeline d'erreur

- [x] Écrire `comic_vault/tests/unit/test_gui_error_dialogs_sprint13.py`
- [x] Couvrir mapping `Exception -> ErrorCategory -> Message`
- [x] Lancer RED :
	- `uv run pytest comic_vault/tests/unit/test_gui_error_dialogs_sprint13.py -v`

### Ticket S13-T02 — Implémentation GREEN gestion d'erreur

- [x] Créer `comic_vault/gui/windows/error_dialog.py`
- [x] Ajouter état erreur dans `AppState` + branchement `MainWindow`
- [x] Harmoniser erreurs core fréquentes (archive invalide, dépendance manquante, conflit fichier)

### Ticket S13-T03 — REFACTOR + doc sprint

- [x] Refactor centralisation du handler d'erreur
- [x] Mettre à jour les 5 docs cibles

**Critère de complétion Sprint 13**
- Preuve RED -> GREEN -> REFACTOR
- Chaque erreur critique affiche un message compréhensible et une action utilisateur.

---

## Sprint 14 — Recherche et filtres bibliothèque ✅

**Objectif** : recherche rapide et filtres combinables dans la bibliothèque locale.

### Ticket S14-T01 — Tests RED requêtes de recherche

- [x] Écrire `comic_vault/tests/unit/test_library_search_sprint14.py`
- [x] Couvrir filtres (format, langue, année), tri et recherche texte
- [x] Lancer RED :
	- `uv run pytest comic_vault/tests/unit/test_library_search_sprint14.py -v`

### Ticket S14-T02 — Implémentation GREEN repository + GUI

- [x] Étendre `comic_vault/core/library.py` (requêtes indexées)
- [x] Créer `comic_vault/gui/widgets/search_panel.py`
- [x] Intégrer dans `comic_vault/gui/windows/library_window.py`

### Ticket S14-T03 — REFACTOR + doc sprint

- [x] Optimiser index et signatures des requêtes
- [x] Mettre à jour les 5 docs cibles

**Critère de complétion Sprint 14**
- Preuve RED -> GREEN -> REFACTOR
- Recherche multi-critères stable et déterministe.

---

## Sprint 15 — Jobs en arrière-plan (scan/convert/enrich) ✅

**Objectif** : exécuter les tâches longues sans bloquer l'interface.

### Ticket S15-T01 — Tests RED queue de jobs

- [x] Écrire `comic_vault/tests/unit/test_job_queue_sprint15.py`
- [x] Couvrir enfilement, progression, annulation, erreur
- [x] Lancer RED :
	- `uv run pytest comic_vault/tests/unit/test_job_queue_sprint15.py -v`

### Ticket S15-T02 — Implémentation GREEN queue + manager

- [x] Créer `comic_vault/core/job_queue.py`
- [x] Créer `comic_vault/gui/job_manager.py`
- [x] Brancher sur conversion/enrichissement/scan bibliothèque

### Ticket S15-T03 — REFACTOR + doc sprint

- [x] Isoler scheduler/worker/adaptateur UI
- [x] Mettre à jour les 5 docs cibles

**Critère de complétion Sprint 15**
- Preuve RED -> GREEN -> REFACTOR
- L'UI reste réactive durant les tâches longues.

---

## Sprint 16 — Miniatures et cache intelligent ✅

**Objectif** : accélérer l'exploration de bibliothèque avec miniatures persistées.

### Ticket S16-T01 — Tests RED cache

- [x] Écrire `comic_vault/tests/unit/test_thumbnail_cache_sprint16.py`
- [x] Couvrir hit/miss, invalidation mtime, éviction LRU
- [x] Lancer RED :
	- `uv run pytest comic_vault/tests/unit/test_thumbnail_cache_sprint16.py -v`

### Ticket S16-T02 — Implémentation GREEN cache + grille

- [x] Créer `comic_vault/core/cache.py`
- [x] Créer `comic_vault/gui/widgets/thumbnail_grid.py`
- [x] Intégrer avec `image_ops` et `LibraryWindow`

### Ticket S16-T03 — REFACTOR + doc sprint

- [x] Ajouter instrumentation perf (temps génération, hit ratio)
- [x] Mettre à jour les 5 docs cibles

**Critère de complétion Sprint 16**
- Preuve RED -> GREEN -> REFACTOR
- Chargement visiblement accéléré de la bibliothèque.

---

## Sprint 17 — Watch mode (surveillance de dossiers) 🔲

**Objectif** : auto-indexer les nouvelles archives via surveillance de dossiers.

### Ticket S17-T01 — Tests RED watch mode

- [ ] Écrire `comic_vault/tests/unit/test_watch_mode_sprint17.py`
- [ ] Couvrir debounce, filtrage extensions, stabilité des notifications
- [ ] Lancer RED :
	- `uv run pytest comic_vault/tests/unit/test_watch_mode_sprint17.py -v`

### Ticket S17-T02 — Implémentation GREEN service watch

- [ ] Créer `comic_vault/core/watch_service.py`
- [ ] Brancher start/stop dans `AppState` et `LibraryWindow`
- [ ] Déclencher re-scan incrémental

### Ticket S17-T03 — REFACTOR + doc sprint

- [ ] Sécuriser arrêt/reprise watcher
- [ ] Mettre à jour les 5 docs cibles

**Critère de complétion Sprint 17**
- Preuve RED -> GREEN -> REFACTOR
- Ajout/suppression de fichiers répercuté sans action manuelle.

---

## Sprint 18 — Enrichissement métadonnées multi-source 🔲

**Objectif** : combiner plusieurs sources avec score de confiance et fusion contrôlée.

### Ticket S18-T01 — Tests RED fusion multi-source

- [ ] Écrire `comic_vault/tests/unit/test_multi_source_enrichment_sprint18.py`
- [ ] Couvrir priorité des sources, conflits de champs, score confiance
- [ ] Lancer RED :
	- `uv run pytest comic_vault/tests/unit/test_multi_source_enrichment_sprint18.py -v`

### Ticket S18-T02 — Implémentation GREEN orchestrateur

- [ ] Étendre `comic_vault/core/metadata_enrichment.py` en mode multi-source
- [ ] Ajouter au moins un client source secondaire
- [ ] Ajouter aperçu de fusion dans `metadata_editor.py`

### Ticket S18-T03 — REFACTOR + doc sprint

- [ ] Extraire `MergePolicy` explicite
- [ ] Mettre à jour les 5 docs cibles

**Critère de complétion Sprint 18**
- Preuve RED -> GREEN -> REFACTOR
- Fusion non destructive conservée avec traçabilité de source.

---

## Sprint 19 — Scénarios E2E haut niveau 🔲

**Objectif** : sécuriser les parcours utilisateur complets (non-régression fonctionnelle).

### Ticket S19-T01 — Définition RED des parcours E2E

- [ ] Écrire `comic_vault/tests/integration/test_e2e_sprint19.py`
- [ ] Couvrir parcours : ouvrir, lire, rechercher, enrichir, convertir
- [ ] Lancer RED :
	- `uv run pytest comic_vault/tests/integration/test_e2e_sprint19.py -v`

### Ticket S19-T02 — Implémentation GREEN harness E2E

- [ ] Stabiliser fixtures et helpers de scénario
- [ ] Rendre les parcours E2E passants et déterministes

### Ticket S19-T03 — REFACTOR + doc sprint

- [ ] Réduire flakiness (isolation des états temporaires)
- [ ] Mettre à jour les 5 docs cibles

**Critère de complétion Sprint 19**
- Preuve RED -> GREEN -> REFACTOR
- Les parcours critiques sont couverts bout-en-bout.

---

## Sprint 20 — Packaging et distribution 🔲

**Objectif** : produire une distribution installable et robuste (priorité Windows).

### Ticket S20-T01 — Tests RED packaging/version

- [ ] Écrire `comic_vault/tests/unit/test_packaging_sprint20.py`
- [ ] Couvrir cohérence version + présence artefacts de build
- [ ] Lancer RED :
	- `uv run pytest comic_vault/tests/unit/test_packaging_sprint20.py -v`

### Ticket S20-T02 — Implémentation GREEN release

- [ ] Ajouter script de packaging (ex: PyInstaller)
- [ ] Ajouter script bump version/changelog
- [ ] Ajouter vérification dépendances au démarrage de l'app packagée

### Ticket S20-T03 — REFACTOR + doc sprint

- [ ] Rationaliser la checklist de release
- [ ] Mettre à jour les 5 docs cibles

**Critère de complétion Sprint 20**
- Preuve RED -> GREEN -> REFACTOR
- Build distribuable exécutable validé sur machine cible.

---

## Checklist qualité standard (Sprints 12 -> 20)

- [ ] Tests sprint ciblés :
	- `uv run pytest <fichiers_du_sprint> -v`
- [ ] Lint :
	- `uv run ruff check comic_vault main.py`
- [ ] Typage strict :
	- `uv run mypy --strict comic_vault main.py`
- [ ] Non-régression globale :
	- `uv run pytest comic_vault/tests/unit comic_vault/tests/integration -v`

---

## Backlog V2 (planifié)

- [ ] Rendu visuel réel des thèmes
- [ ] Préférences persistantes utilisateur
- [ ] Recherche et filtres bibliothèque
- [ ] File de jobs en arrière-plan
- [ ] Miniatures avec cache intelligent
- [ ] Watch mode dossiers
- [ ] Gestion d'erreurs orientée utilisateur
- [ ] Enrichissement métadonnées multi-source
- [ ] Tests E2E de parcours utilisateur
- [ ] Packaging/distribution
