"""Panneau logique de recherche/filtres pour la bibliothèque locale."""

from __future__ import annotations

from dataclasses import dataclass

from comic_vault.core.library import LibrarySortBy


@dataclass(frozen=True)
class SearchFilters:
    """Snapshot immuable des filtres de recherche GUI."""

    query: str | None = None
    archive_type: str | None = None
    year: int | None = None
    sort_by: LibrarySortBy = "file_name"
    descending: bool = False


class SearchPanel:
    """Stocke et normalise les critères de recherche saisis côté GUI."""

    def __init__(self) -> None:
        self._query: str | None = None
        self._archive_type: str | None = None
        self._year: int | None = None
        self._sort_by: LibrarySortBy = "file_name"
        self._descending = False

    def set_query(self, value: str | None) -> None:
        """Enregistre la recherche texte normalisée en lowercase."""
        if value is None:
            self._query = None
            return

        normalized = value.strip().lower()
        self._query = normalized if normalized != "" else None

    def set_archive_type(self, value: str | None) -> None:
        """Enregistre le format d'archive avec normalisation du suffixe."""
        if value is None:
            self._archive_type = None
            return

        normalized = value.strip().lower().lstrip(".")
        self._archive_type = normalized if normalized != "" else None

    def set_year(self, value: int | str | None) -> None:
        """Enregistre l'année de filtre ou efface la valeur."""
        if value is None:
            self._year = None
            return

        if isinstance(value, str):
            normalized = value.strip()
            if normalized == "":
                self._year = None
                return
            self._year = int(normalized)
            return

        self._year = value

    def set_sort(self, sort_by: LibrarySortBy, *, descending: bool = False) -> None:
        """Configure la clé et la direction de tri du résultat."""
        self._sort_by = sort_by
        self._descending = descending

    def clear(self) -> None:
        """Réinitialise l'ensemble des filtres à leur état par défaut."""
        self._query = None
        self._archive_type = None
        self._year = None
        self._sort_by = "file_name"
        self._descending = False

    def build_filters(self) -> SearchFilters:
        """Construit un snapshot immuable des filtres actifs."""
        return SearchFilters(
            query=self._query,
            archive_type=self._archive_type,
            year=self._year,
            sort_by=self._sort_by,
            descending=self._descending,
        )
