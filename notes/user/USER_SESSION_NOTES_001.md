# Notes utilisateur pour la SESSION 001

----
L'objectif est de réaliser une application de bureau en Python avec la bibliothèque de _GUI_ [DearPyGui](https://github.com/hoffstadt/dearpygui).
Il y a en premier lieu un objectif pédagogique : perfectionnement en Python, apprentissage des bibliothèques [Pillow](https://pillow.readthedocs.io/en/stable/) et [DearPyGui](https://github.com/hoffstadt/dearpygui).
L'utilisation d'agents de codage IA n'est pas exclu surtout au début pour mettre l'application sur les rails, mais tout doit être fait au niveau de la documentation et du code pour q'un développeur humains puisse travailler sur la base de code facilement sur de longue période sans intervention d'assitants de code.

Cette application doit permettre de :
- lire le contenu des archives _comic books_ au format numérique : CBZ, CBR, CB7, etc.
- lire - au sens de visualiser et permettre la lecture pour humain - d'un _comic book_ ou BD au format numérique : répertoire d'images, format CBZ, CBR, CB7, etc.
- créer une archive numérique au format CBZ, CBR, CB7, etc. à partir d'un répertoire d'image
  - en créant notamment le fichier de metadata attendus par le format et en créant l'archive
- manipuler une archive numérique au format CBZ, CBR, CB7, etc. :
  - accéder et manipuler les metadata de l'archive
  - accéder et manipuler les images de l'archive pour par exemple homogénéiser les formats des images ou faire des opérations en masse sur les images si besoin

Dans un premier temps, propose-moi un plan de mise en oeuvre en incluant la documentation avec une phase d'écriture de spécifications et la mise en place d'une structure de projet en améliorant l'ébauche présente dans `README.md`.
----

```markdown
Read [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/README.md)

Read [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault)

Read [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic-vault)

Read [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/docs/ROADMAP.md)

Read [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/pyproject.toml)

Read [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic-vault/core)

Read [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic-vault/gui)

Read [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic-vault/tests)

Voici un plan de mise en œuvre complet pour **Comic Vault**.

---

## État des lieux

Le projet est une coquille vide : la structure de base (`core/`, `gui/`, `tests/`) existe mais tous les dossiers sont vides. Les dépendances (`dearpygui`, `pillow`) et l'outillage (`ruff`, `mypy`, `pytest`) sont configurés dans pyproject.toml. ROADMAP.md est vide.

---

## Plan de mise en œuvre proposé

### Phase 0 — Documentation & Structure (point de départ)

**Objectif** : poser les bases documentaires et la structure de code avant d'écrire la moindre ligne de logique.

**Livrables :**

| Fichier | Contenu |
|---|---|
| `docs/SPEC.md` | Spécifications fonctionnelles détaillées (cas d'usage, formats supportés, comportements attendus) |
| `docs/ARCHITECTURE.md` | Choix techniques, modules, patterns de conception, flux de données |
| `docs/WALKTHROUGH.md` | Guide d'utilisation pas-à-pas (alimenté au fil du développement) |
| ROADMAP.md | Suivi des sprints et backlog |
| README.md | Mise à jour : vue d'ensemble, démarrage rapide, lien vers docs |

**Structure de projet cible :**

```
comic-vault/
├── comic-vault/                 # Package Python principal
│   ├── __init__.py
│   ├── core/                    # Logique métier (sans GUI)
│   │   ├── __init__.py
│   │   ├── archive.py           # Classe abstraite Archive
│   │   ├── metadata.py          # Modèle de données ComicInfo (XML)
│   │   ├── image_ops.py         # Opérations Pillow (convert, resize, crop…)
│   │   └── formats/             # Implémentations par format
│   │       ├── __init__.py
│   │       ├── cbz.py           # ZIP-based (le plus simple)
│   │       ├── cbr.py           # RAR-based
│   │       └── cb7.py           # 7z-based
│   ├── gui/                     # Interface DearPyGui
│   │   ├── __init__.py
│   │   ├── app.py               # Point d'entrée, init DearPyGui
│   │   ├── windows/             # Fenêtres principales
│   │   │   ├── __init__.py
│   │   │   ├── main_window.py
│   │   │   ├── reader_window.py
│   │   │   └── metadata_editor.py
│   │   └── widgets/             # Composants réutilisables
│   │       ├── __init__.py
│   │       ├── file_browser.py
│   │       ├── image_viewer.py
│   │       └── page_navigator.py
│   └── tests/
│       ├── __init__.py
│       ├── unit/
│       │   ├── test_archive.py
│       │   ├── test_metadata.py
│       │   └── test_image_ops.py
│       ├── integration/
│       │   └── test_cbz_roundtrip.py
│       └── fixtures/            # Fichiers CBZ/CBR de test (petits)
├── docs/
│   ├── SPEC.md
│   ├── ARCHITECTURE.md
│   ├── ROADMAP.md
│   └── WALKTHROUGH.md
├── main.py
├── pyproject.toml
└── README.md
```

---

### Phase 1 — Sprint 1 : Lecture d'archives (Core)

**Périmètre :** uniquement le module `core/`, aucune GUI.

1. Définir l'interface `Archive` (classe abstraite) : `open()`, `list_pages()`, `get_page(index)`, `get_metadata()`, `close()`
2. Implémenter `CbzArchive` (ZIP natif Python, le format le plus simple et le plus courant)
3. Implémenter le modèle `ComicInfo` (parsing/écriture du fichier `ComicInfo.xml` — standard *ComicRack*)
4. Ajouter `CbrArchive` (nécessite `rarfile` ou appel à `unrar`)
5. Ajouter `Cb7Archive` (nécessite `py7zr`)
6. Tests unitaires complets (dont un CBZ minimal en fixture)

> **Point pédagogique** : l'interface abstraite + le pattern Strategy pour les formats.

---

### Phase 2 — Sprint 2 : Opérations sur les images (Core)

1. Module `image_ops.py` avec Pillow : conversion de format (JPEG/PNG/WebP), redimensionnement, rotation, recadrage
2. Opérations en lot : normaliser tous les formats d'une archive, générer des thumbnails
3. Tests unitaires avec des images de test en fixture

> **Point pédagogique** : Pillow, modes colorimétriques, EXIF.

---

### Phase 3 — Sprint 3 : Création d'archives (Core)

1. `CbzWriter` : créer un CBZ depuis un répertoire d'images
2. Génération automatique de `ComicInfo.xml` (avec les métadonnées saisies)
3. Tests roundtrip (créer un CBZ, le relire, vérifier l'intégrité)

---

### Phase 4 — Sprint 4 : GUI — Visionneuse (DearPyGui)

1. Fenêtre principale + barre de menu
2. Explorateur de fichiers pour ouvrir une archive ou un répertoire
3. Visionneuse page par page (`reader_window.py`) avec navigation clavier et boutons
4. Affichage des métadonnées en panneau latéral

> **Point pédagogique** : DearPyGui, texture loading depuis Pillow, callbacks, layout.

---

### Phase 5 — Sprint 5 : GUI — Gestion & édition

1. Éditeur de métadonnées (`metadata_editor.py`)
2. Panneau d'opérations en lot sur les images (avec prévisualisation)
3. Assistant de création d'archive (wizard simple)
4. Drag & drop (si supporté par DearPyGui)

---

## Conventions à inscrire dès le départ

- **Typage strict** : `mypy --strict` doit passer à tout moment
- **Formatage** : `ruff format` avant chaque commit
- **Tests** : `pytest` avec couverture >80% sur `core/`
- **Séparation** : `core/` n'importe jamais `gui/` (testable sans affichage)
- **Dépendances** : ajout via `uv add` uniquement

---

## Prochaine étape concrète

Voulez-vous que je commence directement par :

**A)** Écrire les fichiers de documentation (`SPEC.md`, `ARCHITECTURE.md`, `ROADMAP.md`) et mettre à jour README.md — c'est la Phase 0 complète.

**B)** Créer la structure de fichiers squelette (tous les `__init__.py`, les classes abstraites avec docstrings) en même temps que la doc.

**C)** Les deux en même temps (doc + squelette de code).
```

> Tu peux commencer les 2 en même temps (doc + squelette de code)

```markdown
Read [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/.copilot)

Read [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/main.py)

Created 8 todos

Starting: *Rename package dir comic-vault→comic_vault* (1/8)

Le répertoire comic-vault est invalide comme nom de package Python (le tiret est interdit dans les identifiants). Je le renomme en `comic_vault/` maintenant pendant que tout est vide. 

Ran terminal command: Rename-Item -Path "c:\Users\cvaudry\Documents\Perso\Workspace\comic-vault\comic-vault" -NewName "comic_vault"

Starting: *Create docs: SPEC.md, ARCHITECTURE.md, ROADMAP.md* (2/8)

Maintenant je crée toute la documentation et le code squelette en parallèle. 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/docs/SPEC.md)

 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/docs/ARCHITECTURE.md)

 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/docs/ROADMAP.md)

 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/docs/WALKTHROUGH.md)

Starting: *Update README.md* (3/8)

Replacing 59 lines with 92 lines in [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/README.md)


```

```


Starting: *Create core/ skeleton (archive, metadata, image_ops, formats)* (4/8)

Maintenant le squelette de code — tout en parallèle : 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/__init__.py)

 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/core/archive.py)

 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/core/metadata.py)

 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/core/image_ops.py)

 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/core/formats/__init__.py)

 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/core/formats/cbz.py)

 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/core/formats/cbr.py)

 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/core/formats/cb7.py)

 

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/core/__init__.py)

Starting: *Create gui/ skeleton (app, windows, widgets)* (5/8)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/gui/__init__.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/gui/app.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/gui/windows/__init__.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/gui/windows/main_window.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/gui/windows/reader_window.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/gui/windows/metadata_editor.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/gui/widgets/__init__.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/gui/widgets/file_browser.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/gui/widgets/image_viewer.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/gui/widgets/page_navigator.py)

Starting: *Create tests/ skeleton (unit, integration, fixtures)* (6/8)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/tests/__init__.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/tests/unit/__init__.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/tests/integration/__init__.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/tests/unit/test_archive.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/tests/unit/test_metadata.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/tests/unit/test_image_ops.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/tests/integration/test_cbz_roundtrip.py)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/comic_vault/tests/fixtures/README.md)

Starting: *Update pyproject.toml (package config, deps)* (7/8)

Replacing 17 lines with 38 lines in [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/pyproject.toml)


```

```
Maintenant mettre à jour main.py et synchroniser les dépendances : 

Replacing 7 lines with 15 lines in [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/main.py)


```

```


Starting: *Verify: ruff + mypy pass on skeleton* (8/8)

Ran terminal command: uv add --dev pytest-cov 2>&1 | Select-Object -Last 5 ; uv sync 2>&1 | Select-Object -Last 5
Completed with input: uv add --dev pytest-cov 2>&1 | Select-Object -Last 5 ; uv sync 2>&1 | Select-Object -Last 5

Ran terminal command: uv run ruff check . 2>&1
Completed with input: uv run ruff check . 2>&1

Tous les 65 problèmes sont auto-corrigibles (imports non triés, annotations). Je les fixe :  

Ran terminal command: uv run ruff check . --fix 2>&1 ; uv run ruff format . 2>&1
Completed with input: uv run ruff check . --fix 2>&1 ; uv run ruff format . 2>&1

Ran terminal command: uv run ruff check . 2>&1
Completed with input: uv run ruff check . 2>&1

Replacing 3 lines with 2 lines in [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/pyproject.toml)


```

```


Ran terminal command: uv run ruff check . 2>&1

`ruff check` passe proprement. Maintenant `mypy --strict` :   

Ran terminal command: uv run mypy --strict comic_vault/core comic_vault/gui 2>&1

Ran terminal command: uv run pytest comic_vault/tests/ -v 2>&1 | Select-Object -Last 20

Completed: *Verify: ruff + mypy pass on skeleton* (8/8)

Tout est en place. Voici le bilan de ce qui a été créé :

---

## Résumé — Sprint 0 terminé ✅

### Documentation (docs)

| Fichier | Contenu |
|---------|---------|
| SPEC.md | Spécifications : 6 cas d'usage, formats supportés, ComicInfo.xml, exigences non fonctionnelles |
| ARCHITECTURE.md | Architecture : stack, structure des modules, patterns (ABC, Strategy, dataclass), flux de données, conventions |
| ROADMAP.md | 5 sprints planifiés + backlog post-v1.0 |
| WALKTHROUGH.md | Démarrage rapide (enrichi au Sprint 4) |
| README.md | Revu : fonctionnalités, structure du projet, commandes |

### Squelette de code (comic_vault)

**Changement important** : le dossier `comic-vault/` a été renommé en comic_vault — le tiret est invalide comme identifiant Python.

```
comic_vault/
├── core/
│   ├── archive.py      ← ABC Archive + factory open_archive() + exceptions
│   ├── metadata.py     ← dataclass ComicInfo (16 champs Optional)
│   ├── image_ops.py    ← 5 fonctions Pillow (signatures + docstrings complètes)
│   └── formats/
│       ├── cbz.py      ← CbzArchive + CbzWriter (squelette complet)
│       ├── cbr.py      ← CbrArchive (lecture seule)
│       └── cb7.py      ← Cb7Archive
├── gui/
│   ├── app.py          ← AppState + run()
│   ├── windows/        ← MainWindow, ReaderWindow, MetadataEditor
│   └── widgets/        ← FileBrowser, ImageViewer, PageNavigator
└── tests/
    ├── unit/           ← test_archive.py, test_metadata.py, test_image_ops.py
    └── integration/    ← test_cbz_roundtrip.py
```

### Vérification qualité
- `ruff check` : **✅ All checks passed**
- `mypy --strict` : **✅ no issues found in 18 source files**
- `pytest` : **4 passed, 24 skipped** (les tests futurs sont marqués `pytest.skip` avec le sprint cible)

---

**Prochain sprint (Sprint 1)** : implémenter `CbzArchive.open/close/list_pages/get_page/get_metadata` et `ComicInfo.from_xml_string()`, avec les fixtures CBZ de test.

Made changes.
```

> On laisse le fichier `main.py` à la racine ? C'est la bonne pratique ?

```markdown
Oui, c'est la bonne pratique pour ce type de projet.

main.py à la racine est la convention standard pour les applications Python (par opposition aux bibliothèques). Voici pourquoi c'est adapté ici :

**Pour une application de bureau :**
- main.py à la racine = point d'entrée évident pour un développeur qui clone le dépôt
- C'est la convention de facto pour les projets `uv`/pyproject.toml sans layout `src/`
- `python main.py` ou `uv run python main.py` fonctionne directement depuis la racine

**Alternatives et quand les utiliser :**

| Alternative | Usage |
|---|---|
| main.py à la racine ✅ | Application de bureau, script, outil — **notre cas** |
| `src/comic_vault/__main__.py` | Layout `src/`, invocation via `python -m comic_vault` |
| Point d'entrée pyproject.toml (`[project.scripts]`) | Distribution sur PyPI, commande installable (`comic-vault` dans le PATH) |

La troisième option (`[project.scripts]`) sera utile si un jour tu veux packager l'application pour qu'elle soit installable via `uv tool install`, mais pour un projet personnel en développement actif, main.py à la racine est parfaitement correct et plus simple.
```

> Nous allons arrêter là pour aujourd'hui : sauvegarde la session en cours pour une reprise rapide à la prochaine session.

```markdown
Read [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/notes/sessions)

Created [](file:///c%3A/Users/cvaudry/Documents/Perso/Workspace/comic-vault/notes/sessions/SESSION_001_NOTES.md)

Session sauvegardée dans SESSION_001_NOTES.md.

Le fichier couvre : état du projet, tout ce qui a été créé, les décisions prises (avec rationale), et un ordre d'implémentation recommandé pour le Sprint 1 au prochain démarrage.
```