"""Tests unitaires Sprint 11 pour thèmes visuels clair/sombre."""

from __future__ import annotations

import pytest

from comic_vault.gui.app import AppState
from comic_vault.gui.windows.main_window import MainWindow


class TestThemeState:
    """Tests de gestion d'état du thème courant."""

    def test_default_theme_is_dark(self) -> None:
        state = AppState()

        assert state.current_theme == "dark"

    def test_set_theme_accepts_light_and_dark(self) -> None:
        state = AppState()

        state.set_theme("light")
        first = state.current_theme

        state.set_theme("dark")
        second = state.current_theme

        assert (first, second) == ("light", "dark")

    def test_set_theme_rejects_unknown_value(self) -> None:
        state = AppState()

        with pytest.raises(ValueError):
            state.set_theme("sepia")

    def test_toggle_theme_switches_between_dark_and_light(self) -> None:
        state = AppState()

        assert state.toggle_theme() == "light"
        assert state.toggle_theme() == "dark"

    def test_theme_palette_changes_with_theme(self) -> None:
        state = AppState()

        dark_palette = state.get_theme_palette()
        state.set_theme("light")
        light_palette = state.get_theme_palette()

        assert dark_palette["window_background"] != light_palette["window_background"]


class TestThemeMainWindowShortcut:
    """Tests du raccourci clavier de bascule du thème."""

    def test_shortcut_t_toggles_theme(self) -> None:
        state = AppState()
        window = MainWindow(state)

        window.handle_shortcut("t")
        first = state.current_theme

        window.handle_shortcut("t")
        second = state.current_theme

        assert (first, second) == ("light", "dark")
