"""Tests GUI Sprint 14 pour le panneau de recherche bibliothèque."""

from __future__ import annotations

from pathlib import Path

from comic_vault.gui.app import AppState
from comic_vault.gui.widgets.search_panel import SearchPanel
from comic_vault.gui.windows.library_window import LibraryWindow


class TestSearchPanel:
    """Valide la normalisation des filtres utilisateur."""

    def test_build_filters_normalizes_values(self) -> None:
        panel = SearchPanel()
        panel.set_query("  HERO  ")
        panel.set_archive_type(".CBZ")
        panel.set_year("2025")
        panel.set_sort("indexed_at", descending=True)

        filters = panel.build_filters()

        assert filters.query == "hero"
        assert filters.archive_type == "cbz"
        assert filters.year == 2025
        assert filters.sort_by == "indexed_at"
        assert filters.descending is True


class TestLibraryWindowSearchIntegration:
    """Valide le branchement de la recherche entre widget et état global."""

    def test_search_entries_uses_panel_filters(self, tmp_path: Path) -> None:
        source = tmp_path / "library"
        source.mkdir()
        (source / "hero-one.cbz").write_bytes(b"cbz")
        (source / "villain-one.cb7").write_bytes(b"cb7")

        state = AppState()
        window = LibraryWindow(state)
        window.scan_directory(source, tmp_path / "library.db")

        panel = window.search_panel()
        panel.set_query("hero")
        panel.set_archive_type("cbz")

        result = window.search_entries()

        assert [entry.file_name for entry in result] == ["hero-one.cbz"]

    def test_search_entries_accepts_explicit_overrides(self, tmp_path: Path) -> None:
        source = tmp_path / "library"
        source.mkdir()
        (source / "a.cbz").write_bytes(b"cbz")
        (source / "b.cb7").write_bytes(b"cb7")

        state = AppState()
        window = LibraryWindow(state)
        window.scan_directory(source, tmp_path / "library.db")

        result = window.search_entries(archive_type="cb7")

        assert [entry.archive_type for entry in result] == ["cb7"]
