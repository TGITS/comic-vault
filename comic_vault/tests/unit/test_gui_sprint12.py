"""Tests RED Sprint 12 pour le rendu visuel reel des themes."""

from __future__ import annotations

from pathlib import Path

import pytest

import comic_vault.gui.app as app_module
from comic_vault.core.preferences import Preferences, load_preferences, save_preferences
from comic_vault.gui.app import AppState
from comic_vault.gui.windows.main_window import MainWindow
from comic_vault.gui.windows.reader_window import ReaderWindow


class TestThemeRendering:
    """Specifie le rendu visuel des tokens de theme dans la GUI."""

    def test_main_window_exposes_dark_visual_theme_tokens(self) -> None:
        state = AppState()
        window = MainWindow(state)

        tokens = window.resolve_visual_theme()

        assert tokens["window_background"] == (22, 24, 28)
        assert tokens["text_primary"] == (235, 235, 235)
        assert tokens["accent"] == (82, 161, 255)

    def test_reader_window_exposes_light_visual_theme_tokens(self) -> None:
        state = AppState()
        state.set_theme("light")
        window = ReaderWindow(state)

        tokens = window.resolve_visual_theme()

        assert tokens["window_background"] == (244, 245, 248)
        assert tokens["text_primary"] == (28, 31, 37)
        assert tokens["accent"] == (24, 102, 214)

    def test_theme_is_restored_after_restart_simulation(self, tmp_path: Path) -> None:
        preferences_path = tmp_path / "preferences.json"
        save_preferences(
            preferences_path,
            Preferences(
                theme="light",
                is_double_page_mode=True,
                last_archive_path="C:/Comics/restart.cbz",
                last_page_index=8,
            ),
        )

        restored_state = AppState()
        restored_state.apply_preferences(load_preferences(preferences_path))
        window = MainWindow(restored_state)

        tokens = window.resolve_visual_theme()

        assert restored_state.current_theme == "light"
        assert restored_state.is_double_page_mode is True
        assert restored_state.current_page_index == 8
        assert tokens["window_background"] == (244, 245, 248)

    def test_incomplete_palette_falls_back_to_dark_defaults(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        light_palette = dict(app_module._THEME_PALETTES["light"])
        light_palette.pop("accent")
        monkeypatch.setitem(app_module._THEME_PALETTES, "light", light_palette)

        state = AppState()
        state.set_theme("light")
        window = MainWindow(state)

        tokens = window.resolve_visual_theme()

        assert tokens["window_background"] == (244, 245, 248)
        assert tokens["text_primary"] == (28, 31, 37)
        assert tokens["accent"] == (82, 161, 255)
