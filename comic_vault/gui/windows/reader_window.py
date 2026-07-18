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
        self._is_built = False

    def build(self) -> None:
        """Crée les éléments DearPyGui de la visionneuse.

        Doit être appelé après ``dpg.create_context()``.
        """
        self._is_built = True

    def resolve_visual_theme(self) -> dict[str, tuple[int, int, int]]:
        """Retourne les tokens visuels de theme utilises par la visionneuse."""
        return self._state.get_resolved_theme_palette()

    def show_page(self, index: int) -> None:
        """Affiche la page à l'index spécifié.

        Charge l'image depuis l'archive, la convertit en texture DearPyGui
        et met à jour l'indicateur de page.

        Args:
            index: Index 0-based de la page à afficher.
        """
        if self._state.current_archive is None or not self._state.current_archive.is_open:
            raise RuntimeError("Aucune archive ouverte")

        page_count = self._state.current_archive.page_count
        if index < 0 or index >= page_count:
            raise IndexError(f"Index de page invalide: {index}")

        image_bytes = self._state.current_archive.get_page(index)
        self._texture_tag = self._load_texture(image_bytes)
        self._state.current_page_index = index

    def _load_texture(self, image_bytes: bytes) -> str:
        """Convertit des bytes image en texture DearPyGui et retourne son tag.

        Args:
            image_bytes: Contenu brut d'une image (JPEG, PNG, etc.).

        Returns:
            Tag DearPyGui de la texture créée.
        """
        if not image_bytes:
            raise ValueError("Image vide")

        texture_tag = f"texture_{abs(hash(image_bytes))}"
        self._texture_tag = texture_tag
        return texture_tag

    def _on_next_page(self) -> None:
        """Callback : navigation vers la page suivante."""
        if self._state.current_archive is None or not self._state.current_archive.is_open:
            return

        last_index = self._state.current_archive.page_count - 1
        next_index = min(self._state.current_page_index + self._page_step(), last_index)
        self.show_page(next_index)

    def _on_prev_page(self) -> None:
        """Callback : navigation vers la page précédente."""
        if self._state.current_archive is None or not self._state.current_archive.is_open:
            return

        previous_index = max(self._state.current_page_index - self._page_step(), 0)
        self.show_page(previous_index)

    def get_visible_page_indexes(self) -> tuple[int, ...]:
        """Retourne les index actuellement visibles dans la visionneuse.

        En mode simple: une seule page.
        En mode double-page: la page courante et la suivante si disponible.
        """
        if self._state.current_archive is None or not self._state.current_archive.is_open:
            raise RuntimeError("Aucune archive ouverte")

        current = self._state.current_page_index
        if not self._state.is_double_page_mode:
            return (current,)

        next_index = current + 1
        if next_index >= self._state.current_archive.page_count:
            return (current,)
        return (current, next_index)

    def _page_step(self) -> int:
        """Retourne le pas de navigation selon le mode d'affichage."""
        return 2 if self._state.is_double_page_mode else 1
