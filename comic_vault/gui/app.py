"""
Point d'entrée de l'application graphique Comic Vault.

Ce module initialise DearPyGui, crée l'état global de l'application
(``AppState``) et démarre la boucle d'événements principale.

La séparation entre ``AppState`` (données) et les fenêtres (affichage)
permet de tester la logique d'état sans démarrer la GUI.

Utilisation depuis ``main.py``::

    from comic_vault.gui.app import run
    run()
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from comic_vault.core.archive import Archive, open_archive
from comic_vault.core.job_queue import JobSnapshot
from comic_vault.core.library import (
    LibraryEntry,
    LibraryRepository,
    LibraryScanner,
    LibraryScanSummary,
    LibraryService,
    LibrarySortBy,
)
from comic_vault.core.metadata import ComicInfo
from comic_vault.core.preferences import Preferences, load_preferences
from comic_vault.gui.job_manager import JobManager
from comic_vault.gui.windows.error_dialog import ErrorInfo

ThemeName = Literal["dark", "light"]

_THEME_PALETTES: dict[ThemeName, dict[str, tuple[int, int, int]]] = {
    "dark": {
        "window_background": (22, 24, 28),
        "text_primary": (235, 235, 235),
        "accent": (82, 161, 255),
    },
    "light": {
        "window_background": (244, 245, 248),
        "text_primary": (28, 31, 37),
        "accent": (24, 102, 214),
    },
}

_THEME_REQUIRED_TOKENS: tuple[str, ...] = (
    "window_background",
    "text_primary",
    "accent",
)


def default_preferences_path() -> Path:
    """Retourne le chemin par defaut du fichier de preferences utilisateur."""
    return Path.home() / ".comic-vault" / "preferences.json"


def _resolve_palette(theme: ThemeName) -> dict[str, tuple[int, int, int]]:
    """Construit une palette complete avec fallback des tokens critiques."""
    dark_palette = _THEME_PALETTES["dark"]
    active_palette = _THEME_PALETTES[theme]
    return {
        token: active_palette.get(token, dark_palette[token])
        for token in _THEME_REQUIRED_TOKENS
    }


@dataclass
class AppState:
    """État global de l'application partagé entre toutes les fenêtres.

    Cet objet est passé par référence aux fenêtres et widgets qui
    en ont besoin. Il constitue la source de vérité unique pour
    l'état courant de l'application.

    Attributes:
        current_archive: Archive actuellement ouverte, ou ``None``.
        current_page_index: Index de la page affichée (0-based).
        current_metadata: Métadonnées de l'archive courante, ou ``None``.
        current_theme: Thème visuel courant (`dark` ou `light`).
        is_fullscreen_mode: Indique si l'affichage immersif plein écran est actif.
        is_double_page_mode: Indique si l'affichage double-page est actif.
        library_database_path: Chemin de la base SQLite locale, ou ``None``.
        library_entries: Entrées actuellement indexées dans la bibliothèque.
        library_service: Service de scan/index de bibliothèque, ou ``None``.
    """

    current_archive: Archive | None = field(default=None)
    current_page_index: int = field(default=0)
    current_metadata: ComicInfo | None = field(default=None)
    current_theme: ThemeName = field(default="dark")
    is_fullscreen_mode: bool = field(default=False)
    is_double_page_mode: bool = field(default=False)
    library_database_path: Path | None = field(default=None)
    library_entries: list[LibraryEntry] = field(default_factory=list)
    library_service: LibraryService | None = field(default=None)
    job_manager: JobManager = field(default_factory=JobManager)
    last_error: ErrorInfo | None = field(default=None)

    def reset(self) -> None:
        """Réinitialise l'état (fermeture d'une archive)."""
        self.current_archive = None
        self.current_page_index = 0
        self.current_metadata = None

    def open_archive(self, path: Path) -> None:
        """Ouvre une archive et met à jour l'état global.

        Args:
            path: Chemin vers le fichier archive.

        Raises:
            ArchiveError: Si le fichier ne peut pas être ouvert.
            UnsupportedFormatError: Si le format n'est pas reconnu.
        """
        if self.current_archive is not None and self.current_archive.is_open:
            self.current_archive.close()

        archive = open_archive(path)
        archive.open()

        self.current_archive = archive
        self.current_page_index = 0
        self.current_metadata = archive.get_metadata()

    def configure_library(self, database_path: Path) -> None:
        """Configure le service de bibliothèque locale sur une base SQLite."""
        self.library_database_path = database_path
        scanner = LibraryScanner()
        repository = LibraryRepository(database_path)
        self.library_service = LibraryService(scanner=scanner, repository=repository)

    def scan_library(self, source_root: Path, database_path: Path) -> LibraryScanSummary:
        """Scanne un répertoire puis met à jour l'état de bibliothèque partagé."""
        if self.library_service is None or self.library_database_path != database_path:
            self.configure_library(database_path)

        assert self.library_service is not None
        summary = self.library_service.scan_and_index(source_root)
        self.library_entries = self.library_service.list_library()
        return summary

    def list_library_entries(self) -> list[LibraryEntry]:
        """Retourne une copie des entrées de bibliothèque en mémoire."""
        return list(self.library_entries)

    def search_library_entries(
        self,
        *,
        query: str | None = None,
        archive_type: str | None = None,
        year: int | None = None,
        sort_by: LibrarySortBy = "file_name",
        descending: bool = False,
    ) -> list[LibraryEntry]:
        """Recherche dans la bibliothèque locale selon des filtres combinables."""
        if self.library_service is None:
            return []

        results = self.library_service.search_library(
            query=query,
            archive_type=archive_type,
            year=year,
            sort_by=sort_by,
            descending=descending,
        )
        self.library_entries = list(results)
        return list(results)

    def schedule_library_scan_job(self, source_root: Path, database_path: Path) -> str:
        """Planifie un job de scan de bibliothèque locale."""

        def task(progress: Callable[[int], None]) -> LibraryScanSummary:
            progress(10)
            summary = self.scan_library(source_root, database_path)
            progress(100)
            return summary

        return self.job_manager.submit("scan-library", task)

    def schedule_conversion_job(
        self,
        name: str,
        task: Callable[[Callable[[int], None]], object],
    ) -> str:
        """Planifie un job de conversion d'archive."""
        return self.job_manager.submit(name, task)

    def schedule_enrichment_job(
        self,
        name: str,
        task: Callable[[Callable[[int], None]], object],
    ) -> str:
        """Planifie un job d'enrichissement de métadonnées."""
        return self.job_manager.submit(name, task)

    def run_next_job(self) -> JobSnapshot | None:
        """Exécute le prochain job planifié."""
        return self.job_manager.run_next()

    def get_job(self, job_id: str) -> JobSnapshot:
        """Retourne le snapshot d'un job planifié."""
        return self.job_manager.get(job_id)

    def toggle_fullscreen_mode(self) -> bool:
        """Active/désactive le mode plein écran immersif.

        Returns:
            Nouvel état du mode plein écran.
        """
        self.is_fullscreen_mode = not self.is_fullscreen_mode
        return self.is_fullscreen_mode

    def toggle_double_page_mode(self) -> bool:
        """Active/désactive le mode de lecture double-page.

        Returns:
            Nouvel état du mode double-page.
        """
        self.is_double_page_mode = not self.is_double_page_mode
        return self.is_double_page_mode

    def set_theme(self, theme: str) -> ThemeName:
        """Définit le thème visuel courant.

        Args:
            theme: Nom du thème (`dark` ou `light`).

        Returns:
            Le thème effectivement appliqué.

        Raises:
            ValueError: Si la valeur n'est pas supportée.
        """
        if theme not in _THEME_PALETTES:
            raise ValueError(f"Thème non supporté: {theme}")

        self.current_theme = theme
        return self.current_theme

    def toggle_theme(self) -> ThemeName:
        """Bascule entre thème sombre et clair.

        Returns:
            Le thème actif après bascule.
        """
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        return self.current_theme

    def get_theme_palette(self) -> dict[str, tuple[int, int, int]]:
        """Retourne une copie de la palette du thème courant."""
        return dict(_THEME_PALETTES[self.current_theme])

    def get_resolved_theme_palette(self) -> dict[str, tuple[int, int, int]]:
        """Retourne la palette courante avec fallback sur les tokens `dark`.

        Ce mode est utilise pour le rendu visuel afin d'eviter une UI
        partiellement stylée si une palette ne contient pas tous les tokens.
        """
        return _resolve_palette(self.current_theme)

    def apply_preferences(self, preferences: Preferences) -> None:
        """Applique les preferences persistantes sur l'etat en memoire."""
        self.set_theme(preferences.theme)
        self.is_double_page_mode = preferences.is_double_page_mode
        self.current_page_index = preferences.last_page_index

    def export_preferences(self) -> Preferences:
        """Construit un snapshot des preferences depuis l'etat courant."""
        archive_path = None
        if self.current_archive is not None:
            archive_path = str(self.current_archive.path)

        return Preferences(
            theme=self.current_theme,
            is_double_page_mode=self.is_double_page_mode,
            last_archive_path=archive_path,
            last_page_index=self.current_page_index,
        )

    def set_error(self, error: ErrorInfo) -> None:
        """Enregistre la derniere erreur utilisateur dans l'etat global."""
        self.last_error = error

    def clear_error(self) -> None:
        """Efface la derniere erreur utilisateur de l'etat global."""
        self.last_error = None


def run(preferences_path: Path | None = None) -> None:
    """Initialise DearPyGui et démarre la boucle d'événements principale.

    C'est le point d'entrée unique de l'interface graphique,
    appelé depuis ``main.py``.
    """
    state = AppState()
    resolved_preferences_path = preferences_path or default_preferences_path()
    state.apply_preferences(load_preferences(resolved_preferences_path))

    # Imports différés pour éviter les cycles app <-> windows.
    from comic_vault.gui.windows.library_window import LibraryWindow
    from comic_vault.gui.windows.main_window import MainWindow
    from comic_vault.gui.windows.reader_window import ReaderWindow

    reader_window = ReaderWindow(state)
    library_window = LibraryWindow(state)
    main_window = MainWindow(state)
    main_window.bind_reader(reader_window)
    main_window.bind_library(library_window)

    main_window.build()
    reader_window.build()
    library_window.build()
