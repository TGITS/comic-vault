"""Fenêtre logique de bibliothèque locale pour la GUI Sprint 6."""

from __future__ import annotations

from pathlib import Path

from comic_vault.core.cache import ThumbnailCache
from comic_vault.core.library import LibraryEntry, LibraryScanSummary, LibrarySortBy
from comic_vault.gui.app import AppState
from comic_vault.gui.widgets.search_panel import SearchPanel
from comic_vault.gui.widgets.thumbnail_grid import ThumbnailGrid


class LibraryWindow:
    """Expose les actions de scan et listing de bibliothèque côté GUI."""

    TAG = "library_window"

    def __init__(self, state: AppState) -> None:
        self._state = state
        self._search_panel = SearchPanel()
        self._thumbnail_grid: ThumbnailGrid | None = None
        self._is_built = False

    def build(self) -> None:
        """Initialise la fenêtre de bibliothèque dans la GUI."""
        if self._thumbnail_grid is None:
            self.configure_thumbnail_cache(Path.home() / ".comic-vault" / "thumbnail-cache")
        self._is_built = True

    def configure_thumbnail_cache(self, cache_dir: Path, max_items: int = 256) -> None:
        """Configure le cache de miniatures utilisé par la grille bibliothèque."""
        cache = ThumbnailCache(cache_dir=cache_dir, max_items=max_items)
        self._thumbnail_grid = ThumbnailGrid(cache)

    def get_entry_thumbnail(self, source_path: Path, image_bytes: bytes) -> bytes:
        """Retourne une miniature d'entrée en s'appuyant sur le cache local."""
        if self._thumbnail_grid is None:
            self.configure_thumbnail_cache(Path.home() / ".comic-vault" / "thumbnail-cache")

        assert self._thumbnail_grid is not None
        return self._thumbnail_grid.get_or_create(source_path, image_bytes)

    def scan_directory(self, source_root: Path, database_path: Path) -> LibraryScanSummary:
        """Scanne un répertoire et met à jour la bibliothèque locale partagée."""
        return self._state.scan_library(source_root, database_path)

    def list_entries(self) -> list[LibraryEntry]:
        """Retourne les entrées de bibliothèque visibles côté GUI."""
        return self._state.list_library_entries()

    def search_panel(self) -> SearchPanel:
        """Expose le panneau logique de filtres pour la bibliothèque."""
        return self._search_panel

    def search_entries(
        self,
        *,
        query: str | None = None,
        archive_type: str | None = None,
        year: int | None = None,
        sort_by: LibrarySortBy | None = None,
        descending: bool | None = None,
    ) -> list[LibraryEntry]:
        """Recherche dans la bibliothèque via les filtres panel ou override explicite."""
        filters = self._search_panel.build_filters()
        resolved_sort_by: LibrarySortBy = sort_by or filters.sort_by
        resolved_descending = filters.descending if descending is None else descending

        return self._state.search_library_entries(
            query=filters.query if query is None else query,
            archive_type=filters.archive_type if archive_type is None else archive_type,
            year=filters.year if year is None else year,
            sort_by=resolved_sort_by,
            descending=resolved_descending,
        )
