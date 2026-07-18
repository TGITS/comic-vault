"""Tests unitaires Sprint 8 pour mode plein ecran et double-page."""

from __future__ import annotations

from pathlib import Path

from comic_vault.core.archive import Archive
from comic_vault.core.metadata import ComicInfo
from comic_vault.gui.app import AppState
from comic_vault.gui.windows.main_window import MainWindow
from comic_vault.gui.windows.reader_window import ReaderWindow


class FakeArchive(Archive):
    """Archive factice pour tester la navigation de lecture."""

    def __init__(self, path: Path, pages: list[bytes]) -> None:
        super().__init__(path)
        self._pages = pages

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
        return None


def _create_reader(page_count: int = 5) -> tuple[AppState, ReaderWindow, MainWindow]:
    pages = [f"p{idx}".encode() for idx in range(page_count)]
    archive = FakeArchive(Path("fixture.cbz"), pages=pages)
    archive.open()

    state = AppState(current_archive=archive, current_page_index=0)
    reader = ReaderWindow(state)
    main = MainWindow(state)
    main.bind_reader(reader)
    return state, reader, main


class TestImmersiveShortcuts:
    """Tests des raccourcis plein ecran et double-page."""

    def test_fullscreen_shortcut_toggles_state(self) -> None:
        state, _reader, main = _create_reader()

        main.handle_shortcut("f")
        assert state.is_fullscreen_mode is True

        main.handle_shortcut("f")
        assert state.is_fullscreen_mode is False

    def test_double_page_shortcut_toggles_state(self) -> None:
        state, _reader, main = _create_reader()

        main.handle_shortcut("d")
        assert state.is_double_page_mode is True

        main.handle_shortcut("d")
        assert state.is_double_page_mode is False


class TestDoublePageNavigation:
    """Tests de rendu logique et navigation en double-page."""

    def test_visible_pages_single_mode(self) -> None:
        _state, reader, _main = _create_reader(page_count=4)

        reader.show_page(1)

        assert reader.get_visible_page_indexes() == (1,)

    def test_visible_pages_double_mode(self) -> None:
        state, reader, main = _create_reader(page_count=4)
        main.handle_shortcut("d")

        reader.show_page(2)

        assert state.is_double_page_mode is True
        assert reader.get_visible_page_indexes() == (2, 3)

    def test_next_prev_steps_two_pages_in_double_mode(self) -> None:
        state, reader, main = _create_reader(page_count=5)
        main.handle_shortcut("d")

        reader.show_page(0)
        reader._on_next_page()
        assert state.current_page_index == 2

        reader._on_next_page()
        assert state.current_page_index == 4

        reader._on_prev_page()
        assert state.current_page_index == 2
