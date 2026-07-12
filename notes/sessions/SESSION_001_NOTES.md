# Session 11 — Initialisation du projet Comic Vault (2026-07-12)

**Résumé** : Sprint 0 complet — documentation, structure du projet et squelette de code créés de zéro.

---

## Contexte du projet

Application de bureau Python pour lire, visualiser et gérer des comics numériques (CBZ, CBR, CB7).
- **GUI** : DearPyGui
- **Images** : Pillow
- **Objectif pédagogique** : perfectionnement Python, apprentissage DearPyGui et Pillow
- **Gestionnaire de paquets** : `uv`

---

## Travail réalisé

### Renommage du package
- ✅ `comic-vault/` → `comic_vault/` (tiret invalide comme identifiant Python)

### Documentation créée
- ✅ `docs/SPEC.md` — 6 cas d'usage, formats supportés (CBZ/CBR/CB7), ComicInfo.xml, exigences non fonctionnelles
- ✅ `docs/ARCHITECTURE.md` — stack, modules, patterns (ABC Archive, Strategy, dataclass ComicInfo), flux de données
- ✅ `docs/ROADMAP.md` — Sprint 0 ✅, Sprints 1–5 planifiés, backlog post-v1.0
- ✅ `docs/WALKTHROUGH.md` — préambule (à enrichir au Sprint 4)
- ✅ `README.md` — revu entièrement

### Squelette de code créé
```
comic_vault/
├── core/
│   ├── archive.py        ← ABC Archive + factory open_archive() + ArchiveError/UnsupportedFormatError/DependencyError
│   ├── metadata.py       ← dataclass ComicInfo (16 champs Optional), COMIC_INFO_FILENAME
│   ├── image_ops.py      ← 5 fonctions Pillow (convert_format, resize, generate_thumbnail, get_image_info, batch_convert)
│   └── formats/
│       ├── cbz.py        ← CbzArchive + CbzWriter (squelette complet)
│       ├── cbr.py        ← CbrArchive (lecture seule, dépendance rarfile + unrar)
│       └── cb7.py        ← Cb7Archive (dépendance py7zr)
├── gui/
│   ├── app.py            ← dataclass AppState + run()
│   ├── windows/          ← MainWindow, ReaderWindow, MetadataEditor
│   └── widgets/          ← FileBrowser, ImageViewer, PageNavigator
└── tests/
    ├── unit/             ← test_archive.py, test_metadata.py, test_image_ops.py
    ├── integration/      ← test_cbz_roundtrip.py
    └── fixtures/         ← README.md (fichiers CBZ à ajouter au Sprint 1)
```

### Configuration mise à jour
- ✅ `pyproject.toml` : description, `requires-python = ">=3.12"`, `pytest-cov`, `[tool.hatch.build]`, `[tool.pytest.ini_options]`, `[tool.mypy]`, `[tool.ruff]`
- ✅ `main.py` : typé, commentaire TODO Sprint 4 pour appel à `run()`

### Vérification qualité
- `ruff check` : ✅ All checks passed
- `mypy --strict comic_vault/core comic_vault/gui` : ✅ no issues found in 18 source files
- `pytest` : ✅ 4 passed, 24 skipped (skips balisés avec le sprint cible)

---

## Décisions prises

| Décision | Rationale |
|----------|-----------|
| `comic_vault/` avec underscore | Tiret invalide comme identifiant Python |
| `main.py` à la racine | Bonne pratique pour une application de bureau (pas une bibliothèque) |
| `Archive` ABC + factory `open_archive()` | Pattern Strategy : dispatch par extension, lecture/écriture séparées |
| CBR lecture seule | Format RAR propriétaire, pas d'écriture possible |
| `ComicInfo` dataclass | Tous les champs `Optional`, sérialisation XML explicite |
| `tests/` dans `comic_vault/` | Cohérent avec la config pytest `testpaths` |
| `requires-python = ">=3.12"` | Support `type X = ...`, `match`, etc. sans contrainte 3.14 excessive |

---

## État du projet au démarrage de la prochaine session

- **Branch** : (non mentionnée — vérifier avec `git status`)
- **Tests** : 4 passed / 24 skipped — tout le code squelette est du `NotImplementedError`
- **Qualité** : ruff ✅ mypy ✅

---

## Prochaine session — Sprint 1 : Lecture d'archives

Ordre recommandé d'implémentation :

1. **`ComicInfo.from_xml_string()`** et **`to_xml_string()`** (`core/metadata.py`)
   - Utiliser `xml.etree.ElementTree`
   - Gérer les champs entiers (`volume`, `year`, `month`, `page_count`)
   - Lever `ValueError` si XML malformé

2. **Créer les fixtures de test** (`tests/fixtures/minimal.cbz`, `no_metadata.cbz`)
   - Script Python one-shot pour générer des CBZ minimaux avec des PNG 1×1

3. **`CbzArchive.open/close/list_pages/get_page/get_metadata()`** (`core/formats/cbz.py`)
   - Utiliser `zipfile` stdlib
   - Filtrer les entrées non-images dans `list_pages()`
   - Tri alphanumérique des noms

4. **Activer les tests unitaires** dans `test_archive.py` et `test_metadata.py`

5. **`Cb7Archive`** (`core/formats/cb7.py`) — `uv add py7zr`

6. **`CbrArchive`** (`core/formats/cbr.py`) — `uv add rarfile` (tester sans unrar installé)

**Commandes de démarrage :**
```powershell
cd C:\Users\cvaudry\Documents\Perso\Workspace\comic-vault
.venv\Scripts\Activate.ps1
uv run pytest comic_vault/tests/ -v
uv run mypy --strict comic_vault/core comic_vault/gui
```
