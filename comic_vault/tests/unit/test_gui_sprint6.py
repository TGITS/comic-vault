"""Tests unitaires Sprint 6 pour l'intégration GUI de la bibliothèque locale."""

from __future__ import annotations

from pathlib import Path

from comic_vault.gui.app import AppState
from comic_vault.gui.windows.library_window import LibraryWindow
from comic_vault.gui.windows.main_window import MainWindow


class TestLibraryWindow:
    """Tests de la fenêtre logique de bibliothèque locale."""

    def test_scan_directory_updates_state_library_entries(self, tmp_path: Path) -> None:
        """Un scan via la GUI doit mettre à jour l'état de bibliothèque partagé."""
        source = tmp_path / "library"
        source.mkdir()
        (source / "issue-1.cbz").write_bytes(b"cbz")
        (source / "ignore.txt").write_text("x", encoding="utf-8")

        state = AppState()
        window = LibraryWindow(state)

        summary = window.scan_directory(source, tmp_path / "library.db")

        assert summary.scanned_files == 1
        assert summary.indexed_files == 1
        assert [entry.file_name for entry in window.list_entries()] == ["issue-1.cbz"]


class TestMainWindowLibraryIntegration:
    """Tests de branchement entre MainWindow et la bibliothèque."""

    def test_on_scan_library_routes_to_library_window(self, tmp_path: Path) -> None:
        """MainWindow doit déléguer le scan à la fenêtre bibliothèque liée."""
        calls: list[tuple[Path, Path]] = []

        class FakeLibraryWindow:
            def scan_directory(self, source_root: Path, database_path: Path) -> None:
                calls.append((source_root, database_path))

        state = AppState()
        main_window = MainWindow(state)
        main_window.bind_library(FakeLibraryWindow())

        source = tmp_path / "src"
        source.mkdir()
        database = tmp_path / "db.sqlite3"

        main_window._on_scan_library(source, database)

        assert calls == [(source, database)]
