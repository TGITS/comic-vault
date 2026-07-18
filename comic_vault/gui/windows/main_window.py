"""
Fenêtre principale de l'application Comic Vault.

Gère le layout global de l'interface : barre de menu, disposition
des panneaux principaux et coordination des autres fenêtres.

La fenêtre principale est créée en premier et reste ouverte pendant
toute la durée d'exécution de l'application.
"""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from comic_vault.gui.app import AppState
from comic_vault.gui.widgets.file_browser import FileBrowser
from comic_vault.gui.windows.error_dialog import ErrorInfo, classify_error


class _ReaderActions(Protocol):
    """Contrat minimal des actions de navigation de la visionneuse."""

    def _on_next_page(self) -> None:
        """Va à la page suivante."""

    def _on_prev_page(self) -> None:
        """Revient à la page précédente."""


class _LibraryActions(Protocol):
    """Contrat minimal des actions de bibliothèque locale."""

    def scan_directory(self, source_root: Path, database_path: Path) -> object:
        """Scanne un répertoire et met à jour l'index local."""


class MainWindow:
    """Fenêtre principale de l'application.

    Args:
        state: État global de l'application.
    """

    # Tag DearPyGui utilisé pour identifier la fenêtre principale
    TAG = "main_window"

    def __init__(self, state: AppState) -> None:
        self._state = state
        self._reader: _ReaderActions | None = None
        self._library: _LibraryActions | None = None
        self._is_built = False

    def bind_reader(self, reader: _ReaderActions) -> None:
        """Associe la fenêtre de lecture à la fenêtre principale."""
        self._reader = reader

    def bind_library(self, library: _LibraryActions) -> None:
        """Associe la fenêtre de bibliothèque à la fenêtre principale."""
        self._library = library

    def build(self) -> None:
        """Crée et enregistre tous les éléments DearPyGui de la fenêtre.

        Doit être appelé une seule fois, après ``dpg.create_context()``.
        """
        self._is_built = True

    def resolve_visual_theme(self) -> dict[str, tuple[int, int, int]]:
        """Retourne les tokens visuels de theme utilises par la fenetre.

        Le rendu utilise une palette resolue avec fallback afin de garantir
        la presence des tokens critiques meme en cas de palette incomplete.
        """
        return self._state.get_resolved_theme_palette()

    def handle_shortcut(self, key: str) -> None:
        """Traite un raccourci clavier de navigation ou fermeture."""
        normalized = key.strip().lower()

        if normalized in {"f", "f11", "fullscreen"}:
            self._state.toggle_fullscreen_mode()
            return

        if normalized in {"d", "double", "double_page"}:
            self._state.toggle_double_page_mode()
            return

        if normalized in {"t", "theme", "toggle_theme"}:
            self._state.toggle_theme()
            return

        if normalized in {"right", "arrow_right", "→"} and self._reader is not None:
            self._reader._on_next_page()
            return

        if normalized in {"left", "arrow_left", "←"} and self._reader is not None:
            self._reader._on_prev_page()
            return

        if normalized in {"escape", "esc"}:
            self._on_close()

    def _on_open_file(self) -> None:
        """Callback : l'utilisateur clique sur Fichier → Ouvrir."""
        browser = FileBrowser(
            callback=self._state.open_archive,
            extensions=[".cbz", ".cbr", ".cb7"],
            label="Ouvrir un comic",
        )
        browser.show()

    def _on_close(self) -> None:
        """Callback : fermeture de l'archive courante."""
        if self._state.current_archive is not None and self._state.current_archive.is_open:
            self._state.current_archive.close()
        self._state.reset()

    def _on_about(self) -> None:
        """Callback : affiche la fenêtre À propos."""
        return None

    def report_error(self, exc: BaseException) -> ErrorInfo:
        """Classifie une erreur et met a jour l'etat global utilisateur."""
        info = classify_error(exc)
        self._state.set_error(info)
        return info

    def _on_scan_library(self, source_root: Path, database_path: Path) -> None:
        """Callback : lance un scan de bibliothèque locale via la fenêtre dédiée."""
        if self._library is None:
            raise RuntimeError("Fenêtre bibliothèque non liée")

        self._library.scan_directory(source_root, database_path)

    def _on_drop_files(self, dropped_paths: list[str] | tuple[str, ...]) -> Path | None:
        """Callback : ouvre le premier fichier archive valide issu d'un glisser-déposer.

        Args:
            dropped_paths: Chemins de fichiers transmis par le système de drop.

        Returns:
            Chemin retenu et ouvert, sinon ``None``.
        """
        browser = FileBrowser(
            callback=self._state.open_archive,
            extensions=[".cbz", ".cbr", ".cb7"],
            label="Drop de comics",
        )
        selected_paths = browser.parse_drop_paths(dropped_paths)
        if not selected_paths:
            return None

        selected = selected_paths[0]
        self._state.open_archive(selected)
        return selected
