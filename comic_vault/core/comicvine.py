"""Client minimal ComicVine pour recherche de métadonnées de comics.

Le client reste volontairement léger pour rester testable hors réseau.
Les appels réseau peuvent être substitués par des doubles en tests unitaires.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode
from urllib.request import urlopen


@dataclass(frozen=True)
class ComicVineIssue:
    """Résultat normalisé d'une recherche d'issue ComicVine."""

    title: str | None = None
    series: str | None = None
    issue_number: str | None = None
    summary: str | None = None
    writer: str | None = None
    publisher: str | None = None
    year: int | None = None
    month: int | None = None


class ComicVineClient:
    """Client HTTP minimal pour interroger l'API ComicVine."""

    def __init__(self, api_key: str, base_url: str = "https://comicvine.gamespot.com/api") -> None:
        if not api_key.strip():
            raise ValueError("api_key ComicVine vide")
        self._api_key = api_key.strip()
        self._base_url = base_url.rstrip("/")

    def search_first_issue(self, query: str) -> ComicVineIssue | None:
        """Retourne la première issue trouvée pour une requête texte.

        Args:
            query: Requête utilisateur libre (titre, série, numéro).

        Returns:
            Une issue normalisée, ou ``None`` si aucun résultat.
        """
        normalized = query.strip()
        if not normalized:
            raise ValueError("query vide")

        params = urlencode(
            {
                "api_key": self._api_key,
                "format": "json",
                "resources": "issue",
                "query": normalized,
                "limit": 1,
            }
        )
        url = f"{self._base_url}/search/?{params}"

        with urlopen(url) as response:  # noqa: S310
            payload = json.loads(response.read().decode("utf-8"))

        results = payload.get("results")
        if not isinstance(results, list) or not results:
            return None

        first = results[0]
        if not isinstance(first, dict):
            return None

        return self._to_issue(first)

    def _to_issue(self, data: dict[str, Any]) -> ComicVineIssue:
        """Convertit une réponse ComicVine brute en ``ComicVineIssue``."""
        volume = data.get("volume")
        series: str | None = None
        publisher: str | None = None
        if isinstance(volume, dict):
            series_value = volume.get("name")
            if isinstance(series_value, str) and series_value.strip():
                series = series_value.strip()

            publisher_obj = volume.get("publisher")
            if isinstance(publisher_obj, dict):
                publisher_value = publisher_obj.get("name")
                if isinstance(publisher_value, str) and publisher_value.strip():
                    publisher = publisher_value.strip()

        name = data.get("name")
        issue_number = data.get("issue_number")
        description = data.get("description")

        year: int | None = None
        month: int | None = None
        cover_date = data.get("cover_date")
        if isinstance(cover_date, str):
            parts = cover_date.split("-")
            if len(parts) >= 2:
                try:
                    year = int(parts[0])
                    month = int(parts[1])
                except ValueError:
                    year = None
                    month = None

        return ComicVineIssue(
            title=name.strip() if isinstance(name, str) and name.strip() else None,
            series=series,
            issue_number=(
                issue_number.strip()
                if isinstance(issue_number, str) and issue_number.strip()
                else None
            ),
            summary=(
                description.strip()
                if isinstance(description, str) and description.strip()
                else None
            ),
            writer=None,
            publisher=publisher,
            year=year,
            month=month,
        )
