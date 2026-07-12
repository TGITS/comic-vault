# Guide d'utilisation — Comic Vault

> Ce document est alimenté au fil du développement des sprints.
> Il sera complété à mesure que les fonctionnalités sont implémentées.

---

## Prérequis

- Python ≥ 3.12
- `uv` installé (`pip install uv` ou voir https://docs.astral.sh/uv/)
- Pour les archives CBR : `unrar` présent dans le PATH système

## Installation

```bash
git clone <repo-url>
cd comic-vault
uv sync
```

## Lancer l'application

```bash
uv run python main.py
```

## Lancer les tests

```bash
uv run pytest comic_vault/tests/ -v
```

---

*Le guide sera enrichi à partir du Sprint 4 (GUI : Visionneuse).*
