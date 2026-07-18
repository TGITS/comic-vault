# Architecture Technique — Comic Vault

> Version : 0.1.0 — Statut : Brouillon
> Dernière mise à jour : 2026-07-12

---

## 1. Stack technologique

| Couche | Bibliothèque | Version | Rôle |
|--------|-------------|---------|------|
| GUI | [DearPyGui](https://github.com/hoffstadt/dearpygui) | ≥ 2.3 | Interface graphique GPU-accelerée |
| Images | [Pillow](https://pillow.readthedocs.io) | ≥ 10 | Lecture, décodage, transformation d'images |
| Archives ZIP | `zipfile` | stdlib | Lecture/écriture CBZ |
| Archives RAR | `rarfile` | ≥ 4.1 | Lecture CBR (nécessite `unrar` en PATH) |
| Archives 7z | `py7zr` | ≥ 0.21 | Lecture/écriture CB7 |
| Métadonnées | `xml.etree.ElementTree` | stdlib | Parsing/écriture ComicInfo.xml |
| Qualité | `ruff`, `mypy` | — | Lint, format, typage statique |
| Tests | `pytest` | ≥ 8 | Tests unitaires et d'intégration |
| Packaging | `uv` + `pyproject.toml` | — | Gestion de l'environnement et des dépendances |

---

## 2. Structure des modules

```
comic_vault/                  # Package Python principal
│
├── core/                     # Logique métier — indépendante de tout GUI
│   ├── archive.py            # Classe abstraite Archive (interface commune)
│   ├── metadata.py           # Modèle ComicInfo + parsing XML
│   ├── image_ops.py          # Opérations sur les images via Pillow
│   └── formats/              # Implémentations concrètes par format
│       ├── cbz.py            # CbzArchive + CbzWriter
│       ├── cbr.py            # CbrArchive (lecture seule)
│       └── cb7.py            # Cb7Archive + Cb7Writer
│
└── gui/                      # Interface graphique DearPyGui
    ├── app.py                # Initialisation de l'application, boucle principale
    ├── windows/              # Fenêtres complètes
    │   ├── main_window.py    # Fenêtre principale (menu, layout global)
    │   ├── reader_window.py  # Visionneuse de pages
    │   └── metadata_editor.py# Formulaire d'édition de métadonnées
    └── widgets/              # Composants DearPyGui réutilisables
        ├── file_browser.py   # Sélecteur de fichiers/répertoires
        ├── image_viewer.py   # Affichage d'image avec zoom
        └── page_navigator.py # Contrôles de navigation (prev/next/goto)
```

> **Règle fondamentale** : `core/` ne doit jamais importer depuis `gui/`.
> La logique métier est testable sans affichage graphique.

---

## 3. Patterns de conception

### 3.1 Archive — Template Method / Strategy

`Archive` est une classe abstraite (ABC) définissant l'interface commune.
Chaque format (`CbzArchive`, `CbrArchive`, `Cb7Archive`) fournit une implémentation concrète.

```
Archive (ABC)
├── open() → None          [abstractmethod]
├── close() → None         [abstractmethod]
├── list_pages() → list[str]  [abstractmethod]
├── get_page(index) → bytes   [abstractmethod]
├── get_metadata() → ComicInfo | None  [abstractmethod]
├── page_count → int       [property — implémenté dans ABC]
├── __enter__ / __exit__   [context manager — implémenté dans ABC]
│
├── CbzArchive
├── CbrArchive
└── Cb7Archive
```

Un factory `open_archive(path: Path) -> Archive` instancie la bonne implémentation
selon l'extension du fichier.

### 3.2 Writer — Pattern séparé de Reader

La lecture et l'écriture sont séparées en classes distinctes :
- `CbzArchive` — lecture
- `CbzWriter` — création/modification

Raison : CBR est en lecture seule (le format RAR est propriétaire), donc une interface
unifiée lecture/écriture induirait en erreur.

### 3.3 ComicInfo — Dataclass

`ComicInfo` est un `@dataclass` Python. Tous les champs sont `Optional[str | int]`
avec valeur par défaut `None` (un comic peut avoir zéro métadonnées).

Les méthodes `from_xml_string()` / `to_xml_string()` assurent la (dé)sérialisation
vers le format ComicInfo.xml standard.

### 3.4 GUI — Composition de widgets DearPyGui

DearPyGui fonctionne par `tag` (identifiant de composant) et callbacks.
L'architecture GUI suit ces principes :
- Chaque fenêtre/écran est une classe avec une méthode `build()` qui enregistre
  les éléments DearPyGui.
- L'état de l'application (archive courante, page courante) est centralisé dans
  un objet `AppState` passé par référence aux fenêtres.
- Les widgets sont des fonctions ou classes utilitaires qui créent des groupes
  DearPyGui réutilisables.

---

## 4. Flux de données

### Ouverture d'un comic

```
Utilisateur clique "Ouvrir"
  → gui/widgets/file_browser.py  : dialogue fichier
  → core/formats/ (factory)      : open_archive(path)
  → Archive.open()               : décompression en mémoire / index
  → Archive.get_metadata()       : parsing ComicInfo.xml (si présent)
  → Archive.get_page(0)          : bytes de la première image
  → Pillow Image.open(BytesIO)   : décodage de l'image
  → DearPyGui texture            : affichage GPU
```

### Sauvegarde des métadonnées

```
Utilisateur valide le formulaire
  → ComicInfo (dataclass)        : collecte des champs
  → ComicInfo.to_xml_string()    : sérialisation XML
  → CbzWriter.update_metadata()  : remplacement de ComicInfo.xml dans le ZIP
```

### Opération en lot (homogénéisation images)

```
Utilisateur configure + lance
  → Thread worker                : pour ne pas bloquer la GUI
  → Archive.list_pages()         : liste des pages
  → Pour chaque page :
      Archive.get_page(i)        : bytes bruts
      Pillow Image.open()        : décodage
      image_ops.convert()        : transformation (format, qualité, taille)
      bytes résultants           : stockés temporairement
  → CbzWriter.create()          : nouvelle archive avec les images converties
  → Callback vers GUI            : mise à jour barre de progression
```

---

## 5. Gestion des erreurs

| Situation | Comportement attendu |
|-----------|---------------------|
| Fichier corrompu / non lisible | Exception `ArchiveError` propagée → message d'erreur GUI |
| Format non supporté | Exception `UnsupportedFormatError` → message d'erreur GUI |
| `unrar` absent (CBR) | Exception `DependencyError` au moment de l'ouverture |
| `ComicInfo.xml` absent | `get_metadata()` retourne `None` (pas d'erreur) |
| `ComicInfo.xml` malformé | Log d'avertissement, `get_metadata()` retourne `None` |
| Image non décodable dans l'archive | La page est ignorée, log d'avertissement |

---

## 6. Conventions de code

- **Python ≥ 3.12** — Utiliser les nouvelles syntaxes : `type X = ...`, `match`, etc.
- **Typage strict** : tous les paramètres et retours annotés, `Optional[T]` ou `T | None`
- **`mypy --strict`** doit passer sans erreur
- **`ruff format`** avant tout commit
- **Imports** : pas d'import circulaire, `core/` jamais dépendant de `gui/`
- **Docstrings** : style Google (paramètres et retours documentés)
- **Tests** : chaque classe de `core/` a un fichier de test dédié

---

## 7. Dépendances à ajouter

Les dépendances suivantes ne sont pas encore dans `pyproject.toml`
et devront être ajoutées lors de l'implémentation des sprints correspondants :

```bash
# Sprint 1 - formats CBR et CB7
uv add rarfile
uv add py7zr

# (les autres dépendances sont déjà présentes)
```

---

## 8. Extension Sprint 12 — Préférences + rendu visuel de thème

### 8.1 Nouveau composant de persistance

Le module `core/preferences.py` introduit un modèle `Preferences` versionné et
deux fonctions de service :

- `load_preferences(path)`
- `save_preferences(path, preferences)`

Le modèle est validé à la construction (thème supporté, index non négatif,
version de schéma cohérente).

### 8.2 Intégration dans l'état applicatif

`AppState` expose désormais les méthodes :

- `apply_preferences(preferences)`
- `export_preferences()`

Le chargement initial est déclenché au démarrage de `run()` via un chemin
par défaut (`~/.comic-vault/preferences.json`).

### 8.3 Rendu de thème résolu

La logique de rendu de thème utilise une résolution explicite des tokens
critiques (`window_background`, `text_primary`, `accent`) avec fallback
sur la palette `dark` si un token est absent dans la palette active.

La fenêtre principale (`MainWindow`) et la visionneuse (`ReaderWindow`)
exposent ce résultat via `resolve_visual_theme()`.

---

## 9. Extension Sprint 13 — Pipeline d'erreurs utilisateur

### 9.1 Composant de classification

Le module `gui/windows/error_dialog.py` introduit :

- `ErrorCategory` (enum métier)
- `ErrorInfo` (dataclass immutable)
- `classify_error(exc)` (mapping technique -> UI)

Le mapping couvre les erreurs core fréquentes :

- `DependencyError`
- `UnsupportedFormatError`
- `ArchiveError`
- `FileExistsError`
- fallback `UNKNOWN`

### 9.2 Intégration état global + fenêtre principale

- `AppState` stocke désormais `last_error`.
- `AppState.set_error()` et `AppState.clear_error()` centralisent la mutation.
- `MainWindow.report_error(exc)` classe l'exception et met à jour `AppState`.

Ce flux garantit un point unique de vérité pour les erreurs visibles dans l'UI.

---

## 10. Extension Sprint 14 — Recherche bibliothèque optimisée

### 10.1 API de recherche repository

`LibraryRepository` expose désormais une API dédiée :

- `search_entries(query=None, archive_type=None, year=None, sort_by="file_name", descending=False)`

Les signatures sont contraintes par un type littéral pour le tri :

- `LibrarySortBy = Literal["file_name", "indexed_at"]`

### 10.2 Stratégie SQL

- Construction dynamique du `WHERE` selon les filtres actifs.
- Recherche texte via `LIKE` sur `file_name`, `title`, `series` avec normalisation lowercase.
- Filtre `year` via extraction du préfixe ISO sur `indexed_at`.
- Tri déterministe via `ORDER BY <clé> <direction>, archive_path ASC`.

### 10.3 Index SQLite ajoutés

Pour limiter le coût des filtres/tri fréquents, le schéma initialise :

- `idx_library_entries_archive_type`
- `idx_library_entries_indexed_at`
- `idx_library_entries_file_name`

### 10.4 Couche service

`LibraryService.search_library(...)` délègue intégralement au repository afin de :

- conserver une logique SQL unique
- simplifier les futurs branchements GUI (search panel, filtres)
- limiter les divergences de comportement entre appels core et UI

---

## 11. Extension Sprint 15 — Exécution de jobs en arrière-plan

### 11.1 Séparation des responsabilités

Le module `core/job_queue.py` isole désormais trois rôles internes :

- scheduler (`_JobScheduler`) : ordre d'exécution des jobs
- worker (`_JobWorker`) : exécution d'un job et gestion des transitions d'état
- orchestrateur (`JobQueue`) : API publique stable et stockage des records

Cette séparation permet de faire évoluer indépendamment les politiques de
planification et d'exécution.

### 11.2 Adaptateur UI

`gui/job_manager.py` est la façade GUI unique vers `JobQueue`.
`AppState` ne manipule pas directement les détails internes de queue et expose
des méthodes métier (`schedule_*_job`, `run_next_job`, `get_job`).

### 11.3 Flux Sprint 15

1. La GUI planifie un job via `AppState`.
2. `JobManager` délègue à `JobQueue.enqueue`.
3. `run_next_job` déclenche scheduler puis worker.
4. L'état final est lu via `JobSnapshot`.

---

## 12. Extension Sprint 16 — Cache miniatures + grille

### 12.1 Composants

- `core/cache.py` : `ThumbnailCache`, `ThumbnailCacheStats`
- `gui/widgets/thumbnail_grid.py` : `ThumbnailGrid`, `ThumbnailGridStats`
- `gui/windows/library_window.py` : point d'intégration bibliothèque

### 12.2 Règles techniques

- Le cache est indexé par chemin source normalisé (`sha256`).
- La validité d'une entrée est liée au `st_mtime_ns` du fichier source.
- La capacité est bornée via éviction LRU (`OrderedDict`).
- La grille injecte un générateur de miniature (testabilité) et mesure le
  temps de génération avec `perf_counter`.

### 12.3 Métriques exposées

- `ThumbnailCacheStats.hit_ratio`
- `ThumbnailGridStats.generation_count`
- `ThumbnailGridStats.total_generation_time_ms`
- `ThumbnailGridStats.average_generation_time_ms`
