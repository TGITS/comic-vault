"""Tests unitaires Sprint 9 pour le support du glisser-deposer."""

from __future__ import annotations

from pathlib import Path

from comic_vault.gui.app import AppState
from comic_vault.gui.widgets.file_browser import FileBrowser
from comic_vault.gui.windows.main_window import MainWindow


class FakeAppState(AppState):
    """État applicatif factice qui trace les ouvertures d'archives."""

    def __init__(self, opened: list[Path]) -> None:
        super().__init__()
        self._opened = opened

    def open_archive(self, path: Path) -> None:
        self._opened.append(path)


class TestFileBrowserDragAndDrop:
    """Tests de normalisation des chemins issus d'un drop."""

    def test_parse_drop_paths_filters_by_extension(self) -> None:
        browser = FileBrowser(callback=lambda _path: None, extensions=[".cbz", ".cbr", ".cb7"])

        dropped = [
            "C:/comics/issue-01.cbz",
            "C:/comics/readme.txt",
            "C:/comics/issue-02.CBR",
        ]

        paths = browser.parse_drop_paths(dropped)

        assert paths == [Path("C:/comics/issue-01.cbz"), Path("C:/comics/issue-02.CBR")]

    def test_parse_drop_paths_accepts_single_string_payload(self) -> None:
        browser = FileBrowser(callback=lambda _path: None, extensions=[".cbz"])

        paths = browser.parse_drop_paths("C:/comics/solo.cbz")

        assert paths == [Path("C:/comics/solo.cbz")]


class TestMainWindowDragAndDrop:
    """Tests de délégation drop -> ouverture d'archive."""

    def test_on_drop_files_opens_first_supported_archive(self) -> None:
        opened: list[Path] = []
        state = FakeAppState(opened)
        window = MainWindow(state)

        dropped = [
            "C:/tmp/note.txt",
            "C:/tmp/one.cb7",
            "C:/tmp/two.cbz",
        ]

        selected = window._on_drop_files(dropped)

        assert selected == Path("C:/tmp/one.cb7")
        assert opened == [Path("C:/tmp/one.cb7")]

    def test_on_drop_files_returns_none_when_no_supported_file(self) -> None:
        opened: list[Path] = []
        state = FakeAppState(opened)
        window = MainWindow(state)

        selected = window._on_drop_files(["C:/tmp/a.txt", "C:/tmp/b.md"])

        assert selected is None
        assert opened == []
