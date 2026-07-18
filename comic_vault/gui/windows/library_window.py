"""Fenêtre logique de bibliothèque locale pour la GUI Sprint 6."""

from __future__ import annotations

from pathlib import Path

from comic_vault.core.library import LibraryEntry, LibraryScanSummary
from comic_vault.gui.app import AppState


class LibraryWindow:
    """Expose les actions de scan et listing de bibliothèque côté GUI."""

    TAG = "library_window"

    def __init__(self, state: AppState) -> None:
        self._state = state
        self._is_built = False

    def build(self) -> None:
        """Initialise la fenêtre de bibliothèque dans la GUI."""
        self._is_built = True

    def scan_directory(self, source_root: Path, database_path: Path) -> LibraryScanSummary:
        """Scanne un répertoire et met à jour la bibliothèque locale partagée."""
        return self._state.scan_library(source_root, database_path)

    def list_entries(self) -> list[LibraryEntry]:
        """Retourne les entrées de bibliothèque visibles côté GUI."""
        return self._state.list_library_entries()
