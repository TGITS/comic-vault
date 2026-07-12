# Roadmap — Comic Vault

> Dernière mise à jour : 2026-07-12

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

- [ ] Classe abstraite `Archive` (`core/archive.py`)
- [ ] Factory `open_archive(path)` avec dispatch par extension
- [ ] `CbzArchive` — lecture d'archives ZIP (`core/formats/cbz.py`)
- [ ] `ComicInfo` dataclass + parsing XML (`core/metadata.py`)
- [ ] `Cb7Archive` — lecture d'archives 7z (`core/formats/cb7.py`)
- [ ] `CbrArchive` — lecture d'archives RAR (`core/formats/cbr.py`)
- [ ] Tests unitaires : `tests/unit/test_archive.py`, `tests/unit/test_metadata.py`
- [ ] Fixture CBZ minimale pour les tests (`tests/fixtures/`)

**Critère de complétion** : `pytest tests/unit/` passe, `mypy --strict` passe.

---

## Sprint 2 — Core : Opérations sur les images 🔲

**Objectif** : Module Pillow pour transformer les images des archives.

- [ ] `image_ops.convert_format()` — conversion JPEG/PNG/WebP
- [ ] `image_ops.resize()` — redimensionnement avec conservation du ratio
- [ ] `image_ops.generate_thumbnail()` — miniature pour la GUI
- [ ] `image_ops.batch_convert()` — traitement en lot d'une liste d'images
- [ ] Tests unitaires avec images de fixture (`tests/unit/test_image_ops.py`)

**Critère de complétion** : Tests unitaires passent, `mypy --strict` passe.

---

## Sprint 3 — Core : Création et modification d'archives 🔲

**Objectif** : Écrire des archives CBZ depuis des images ou modifier une archive existante.

- [ ] `CbzWriter.create(images, metadata, dest)` — création d'un CBZ
- [ ] `CbzWriter.update_metadata(archive_path, metadata)` — mise à jour ComicInfo.xml
- [ ] `ComicInfo.to_xml_string()` et `to_xml_file()` — sérialisation XML
- [ ] Test roundtrip : créer CBZ → le lire → vérifier intégrité (`tests/integration/`)

**Critère de complétion** : Test roundtrip passe, `mypy --strict` passe.

---

## Sprint 4 — GUI : Visionneuse 🔲

**Objectif** : Interface de lecture de comics avec DearPyGui.

- [ ] `gui/app.py` — initialisation DearPyGui, boucle principale, `AppState`
- [ ] `gui/windows/main_window.py` — layout global, barre de menu
- [ ] `gui/widgets/file_browser.py` — dialogue d'ouverture de fichier
- [ ] `gui/widgets/image_viewer.py` — affichage d'image via texture DearPyGui
- [ ] `gui/widgets/page_navigator.py` — boutons prev/next, indicateur page N/total
- [ ] `gui/windows/reader_window.py` — assemblage visionneuse complète
- [ ] Raccourcis clavier : `←`/`→` pour la navigation, `Échap` pour fermer

**Critère de complétion** : Ouvrir un CBZ et naviguer dans ses pages fonctionne.

---

## Sprint 5 — GUI : Gestion & édition 🔲

**Objectif** : Fonctionnalités d'édition et de maintenance des archives.

- [ ] `gui/windows/metadata_editor.py` — formulaire d'édition ComicInfo
- [ ] Panneau d'inspection de contenu (liste des pages avec propriétés)
- [ ] Assistant de création d'archive depuis un répertoire
- [ ] Interface pour les opérations en lot (conversion d'images) avec barre de progression
- [ ] Mise à jour du `WALKTHROUGH.md` avec tous les cas d'usage

**Critère de complétion** : UC-03, UC-04, UC-05, UC-06 de la SPEC couverts.

---

## Backlog (post v1.0)

- [ ] Gestion d'une bibliothèque (base de données SQLite, scan de répertoire)
- [ ] Enrichissement de métadonnées depuis ComicVine API
- [ ] Mode plein écran immersif avec double-page
- [ ] Support du glisser-déposer de fichiers
- [ ] Export vers d'autres formats (CB7 ↔ CBZ conversion)
- [ ] Thèmes visuels (clair/sombre)
