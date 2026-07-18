"""Gestion de la persistance des preferences utilisateur.

Ce module fournit un format JSON versionne pour charger/sauvegarder les
preferences de l'application, avec migration simple des payloads legacy.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

ThemeName = Literal["dark", "light"]
CURRENT_SCHEMA_VERSION = 1


@dataclass(eq=True)
class Preferences:
    """Preferences persistantes de l'application.

    Attributes:
        theme: Theme actif (`dark` ou `light`).
        is_double_page_mode: Etat du mode double-page.
        last_archive_path: Derniere archive ouverte, si connue.
        last_page_index: Derniere page visitee (index 0-based).
        schema_version: Version du schema de persistance.
    """

    theme: ThemeName = "dark"
    is_double_page_mode: bool = False
    last_archive_path: str | None = None
    last_page_index: int = 0
    schema_version: int = CURRENT_SCHEMA_VERSION

    def __post_init__(self) -> None:
        if self.theme not in {"dark", "light"}:
            raise ValueError("theme")
        if self.last_page_index < 0:
            raise ValueError("last_page_index")
        if self.schema_version < 1:
            raise ValueError("schema_version")

    def to_dict(self) -> dict[str, object]:
        """Retourne une representation serialisable en JSON."""
        return {
            "schema_version": self.schema_version,
            "theme": self.theme,
            "is_double_page_mode": self.is_double_page_mode,
            "last_archive_path": self.last_archive_path,
            "last_page_index": self.last_page_index,
        }


def _read_json_mapping(path: Path) -> dict[str, object]:
    raw_obj: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw_obj, dict):
        raise ValueError("preferences_payload")

    data: dict[str, object] = {}
    for key, value in raw_obj.items():
        if isinstance(key, str):
            data[key] = value
    return data


def _parse_bool(value: object, fallback: bool) -> bool:
    if isinstance(value, bool):
        return value
    return fallback


def _parse_int(name: str, value: object, fallback: int) -> int:
    if value is None:
        return fallback
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name)
    return value


def _parse_theme(value: object, fallback: ThemeName) -> ThemeName:
    if value is None:
        return fallback
    if value not in {"dark", "light"}:
        raise ValueError("theme")
    return value


def _parse_last_archive_path(value: object) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("last_archive_path")
    return value


def _migrate_payload(data: dict[str, object]) -> Preferences:
    schema_version_raw = data.get("schema_version", 0)
    if isinstance(schema_version_raw, bool) or not isinstance(schema_version_raw, int):
        raise ValueError("schema_version")

    if schema_version_raw == 0:
        return Preferences(
            theme=_parse_theme(data.get("theme"), "dark"),
            is_double_page_mode=False,
            last_archive_path=_parse_last_archive_path(data.get("last_archive_path")),
            last_page_index=_parse_int("last_page_index", data.get("last_page_index"), 0),
            schema_version=CURRENT_SCHEMA_VERSION,
        )

    return Preferences(
        theme=_parse_theme(data.get("theme"), "dark"),
        is_double_page_mode=_parse_bool(data.get("is_double_page_mode"), False),
        last_archive_path=_parse_last_archive_path(data.get("last_archive_path")),
        last_page_index=_parse_int("last_page_index", data.get("last_page_index"), 0),
        schema_version=CURRENT_SCHEMA_VERSION,
    )


def load_preferences(path: Path) -> Preferences:
    """Charge les preferences depuis un fichier JSON.

    Si le fichier n'existe pas, retourne les preferences par defaut.
    """
    if not path.exists():
        return Preferences()

    data = _read_json_mapping(path)
    return _migrate_payload(data)


def save_preferences(path: Path, preferences: Preferences) -> None:
    """Sauvegarde les preferences dans un fichier JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(preferences.to_dict(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
