"""
Visionneuse de comics page par page.

Affiche les pages d'une archive sous forme de texture DearPyGui,
avec contrôles de navigation et zoom.

Flux de données :
    Archive.get_page(index) → bytes
    → Pillow Image → RGBA buffer
    → dpg.add_raw_texture()
    → dpg.add_image()
"""

from __future__ import annotations

from comic_vault.gui.app import AppState


class ReaderWindow:
    """Fenêtre de lecture de comics.

    Args:
        state: État global de l'application.
    """

    TAG = "reader_window"

    def __init__(self, state: AppState) -> None:
        self._state = state
        self._texture_tag: str | None = None

    def build(self) -> None:
        """Crée les éléments DearPyGui de la visionneuse.

        Doit être appelé après ``dpg.create_context()``.
        """
        raise NotImplementedError  # TODO — Sprint 4

    def show_page(self, index: int) -> None:
        """Affiche la page à l'index spécifié.

        Charge l'image depuis l'archive, la convertit en texture DearPyGui
        et met à jour l'indicateur de page.

        Args:
            index: Index 0-based de la page à afficher.
        """
        raise NotImplementedError  # TODO — Sprint 4

    def _load_texture(self, image_bytes: bytes) -> str:
        """Convertit des bytes image en texture DearPyGui et retourne son tag.

        Args:
            image_bytes: Contenu brut d'une image (JPEG, PNG, etc.).

        Returns:
            Tag DearPyGui de la texture créée.
        """
        raise NotImplementedError  # TODO — Sprint 4

    def _on_next_page(self) -> None:
        """Callback : navigation vers la page suivante."""
        raise NotImplementedError  # TODO — Sprint 4

    def _on_prev_page(self) -> None:
        """Callback : navigation vers la page précédente."""
        raise NotImplementedError  # TODO — Sprint 4
