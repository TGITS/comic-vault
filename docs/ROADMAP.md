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

## Backlog (post v1.0)

- [x] Gestion d'une bibliothèque (base de données SQLite, scan de répertoire)
- [x] Enrichissement de métadonnées depuis ComicVine API
- [x] Mode plein écran immersif avec double-page
- [x] Support du glisser-déposer de fichiers
- [x] Export vers d'autres formats (CB7 ↔ CBZ conversion)
- [x] Thèmes visuels (clair/sombre)
