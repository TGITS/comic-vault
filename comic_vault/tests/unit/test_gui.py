"""Tests unitaires de la logique GUI (sans boucle DearPyGui réelle)."""

from __future__ import annotations

from pathlib import Path

import pytest

from comic_vault.core.archive import Archive
from comic_vault.core.metadata import ComicInfo
from comic_vault.gui.app import AppState
from comic_vault.gui.widgets.file_browser import FileBrowser
from comic_vault.gui.widgets.page_navigator import PageNavigator
from comic_vault.gui.windows.main_window import MainWindow
from comic_vault.gui.windows.reader_window import ReaderWindow


class FakeArchive(Archive):
    """Archive factice pour tester la logique GUI."""

    def __init__(self, path: Path, pages: list[bytes], metadata: ComicInfo | None) -> None:
        super().__init__(path)
        self._pages = pages
        self._metadata = metadata

    def open(self) -> None:
        self._is_open = True

    def close(self) -> None:
        self._is_open = False

    def list_pages(self) -> list[str]:
        if not self._is_open:
            raise RuntimeError("archive not open")
        return [f"{idx + 1:03}.png" for idx in range(len(self._pages))]

    def get_page(self, index: int) -> bytes:
        if not self._is_open:
            raise RuntimeError("archive not open")
        return self._pages[index]

    def get_metadata(self) -> ComicInfo | None:
        if not self._is_open:
            raise RuntimeError("archive not open")
        return self._metadata


class TestAppState:
    """Tests de la logique d'état partagée."""

    def test_open_archive_updates_state(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """``open_archive()`` doit ouvrir l'archive et initialiser index + metadata."""
        state = AppState()
        fake = FakeArchive(
            Path("fixture.cbz"),
            pages=[b"a", b"b"],
            metadata=ComicInfo(title="Demo"),
        )

        monkeypatch.setattr("comic_vault.gui.app.open_archive", lambda _path: fake)

        state.open_archive(Path("fixture.cbz"))

        assert state.current_archive is fake
        assert state.current_page_index == 0
        assert state.current_metadata is not None
        assert state.current_metadata.title == "Demo"

    def test_open_archive_closes_previous_archive(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """``open_archive()`` doit fermer l'archive précédente avant remplacement."""
        state = AppState()
        old = FakeArchive(Path("old.cbz"), pages=[b"a"], metadata=None)
        old.open()
        state.current_archive = old

        new = FakeArchive(Path("new.cbz"), pages=[b"x"], metadata=ComicInfo(series="N"))
        monkeypatch.setattr("comic_vault.gui.app.open_archive", lambda _path: new)

        state.open_archive(Path("new.cbz"))

        assert not old.is_open
        assert state.current_archive is new


class TestFileBrowser:
    """Tests de conversion des données de sélection de fichier."""

    def test_on_selected_passes_path_to_callback(self) -> None:
        """Le callback reçoit le chemin sélectionné quand il est présent."""
        selected: list[Path] = []
        browser = FileBrowser(callback=selected.append)

        browser._on_selected(sender=None, app_data={"file_path_name": "C:/tmp/test.cbz"})

        assert selected == [Path("C:/tmp/test.cbz")]

    def test_on_selected_ignores_missing_path(self) -> None:
        """Aucun callback si ``file_path_name`` est absent ou invalide."""
        selected: list[Path] = []
        browser = FileBrowser(callback=selected.append)

        browser._on_selected(sender=None, app_data={})

        assert selected == []


class TestPageNavigator:
    """Tests de logique de navigation entre pages."""

    def test_prev_next_emit_expected_indexes(self) -> None:
        """Prev/Next doivent émettre les bons indexes dans les bornes."""
        calls: list[int] = []
        nav = PageNavigator(parent="x", on_page_change=calls.append, total_pages=3)

        nav.set_current(1)
        nav._on_prev()
        nav._on_next()
        nav._on_next()
        nav._on_next()

        assert calls == [0, 1, 2]

    def test_goto_converts_from_one_based(self) -> None:
        """``_on_goto`` convertit la page UI (1-based) vers index 0-based."""
        calls: list[int] = []
        nav = PageNavigator(parent="x", on_page_change=calls.append, total_pages=5)

        nav._on_goto(sender=None, value=3)

        assert calls == [2]


class TestReaderAndMainWindow:
    """Tests de coordination lecture + raccourcis clavier."""

    def test_reader_next_prev_updates_current_page_index(self) -> None:
        """La navigation reader met à jour ``state.current_page_index`` dans les bornes."""
        state = AppState(
            current_archive=FakeArchive(Path("a.cbz"), pages=[b"1", b"2", b"3"], metadata=None),
        )
        assert state.current_archive is not None
        state.current_archive.open()
        reader = ReaderWindow(state)

        reader.show_page(0)
        reader._on_next_page()
        reader._on_next_page()
        reader._on_next_page()
        reader._on_prev_page()

        assert state.current_page_index == 1

    def test_main_window_shortcuts_route_to_reader_and_reset(self) -> None:
        """Les raccourcis ``right/left/escape`` pilotent la navigation et la fermeture."""
        archive = FakeArchive(
            Path("a.cbz"),
            pages=[b"1", b"2"],
            metadata=ComicInfo(title="A"),
        )
        state = AppState(
            current_archive=archive,
            current_page_index=0,
        )
        assert state.current_archive is not None
        state.current_archive.open()
        reader = ReaderWindow(state)
        main_window = MainWindow(state)
        main_window.bind_reader(reader)

        main_window.handle_shortcut("right")
        main_window.handle_shortcut("left")
        main_window.handle_shortcut("escape")

        assert state.current_archive is None
        assert state.current_page_index == 0
        assert state.current_metadata is None
