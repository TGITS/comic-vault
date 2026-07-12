# Comic Vault

Application de bureau Python pour lire, visualiser et gérer des BD et comics numériques (CBZ, CBR, CB7).

## Fonctionnalités

- **Lecture** : ouvrir et naviguer dans des archives CBZ, CBR, CB7 ou des répertoires d'images
- **Visualisation** : affichage page par page avec zoom et navigation clavier
- **Métadonnées** : consultation et édition du standard ComicInfo.xml
- **Création** : générer un CBZ depuis un répertoire d'images avec métadonnées
- **Maintenance** : homogénéisation des formats d'images en lot

> Objectif pédagogique : apprentissage de [Pillow](https://pillow.readthedocs.io/en/stable/)
> et [DearPyGui](https://github.com/hoffstadt/dearpygui).

## Démarrage rapide

### Prérequis

- Python ≥ 3.12
- [`uv`](https://docs.astral.sh/uv/) (gestionnaire de paquets)
- Pour les archives CBR : `unrar` présent dans le PATH

### Installation

```bash
git clone <repo-url>
cd comic-vault
uv sync
```

### Lancer l'application

```bash
uv run python main.py
```

## Documentation

| Document | Description |
|----------|-------------|
| [docs/SPEC.md](docs/SPEC.md) | Spécifications fonctionnelles (cas d'usage, formats) |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Architecture technique (modules, patterns, flux) |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Sprints et backlog |
| [docs/WALKTHROUGH.md](docs/WALKTHROUGH.md) | Guide d'utilisation pas-à-pas |
| [AGENTS.md](AGENTS.md) | Rôles et conventions pour les agents IA |

## Développement

### Tests & Qualité

```bash
# Tests
uv run pytest comic_vault/tests/ -v

# Vérification du typage
uv run mypy --strict comic_vault/core comic_vault/gui

# Formatage
uv run ruff format .

# Lint
uv run ruff check .
```

### Structure du projet

```
comic-vault/                  # Dépôt
├── comic_vault/              # Package Python principal
│   ├── core/                 # Logique métier (indépendante de la GUI)
│   │   ├── archive.py        # Interface abstraite Archive
│   │   ├── metadata.py       # Modèle ComicInfo + parsing XML
│   │   ├── image_ops.py      # Opérations Pillow sur les images
│   │   └── formats/          # Implémentations par format (cbz, cbr, cb7)
│   ├── gui/                  # Interface graphique DearPyGui
│   │   ├── app.py            # Point d'entrée, boucle principale
│   │   ├── windows/          # Fenêtres (main, reader, metadata editor)
│   │   └── widgets/          # Composants réutilisables
│   └── tests/                # Suite de tests
│       ├── unit/             # Tests unitaires par module core/
│       ├── integration/      # Tests roundtrip (créer → lire → vérifier)
│       └── fixtures/         # Archives et images de test
├── docs/                     # Documentation
├── notes/                    # Notes de session et utilisateur
├── main.py                   # Point d'entrée de l'application
├── pyproject.toml            # Configuration du projet et dépendances
└── README.md                 # Ce fichier
```

## Dépannage

