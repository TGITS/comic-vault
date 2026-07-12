"""
Widget d'affichage d'image avec zoom.

Affiche une image (fournie en bytes) dans un conteneur DearPyGui,
avec support du zoom et de l'ajustement automatique à la fenêtre.

La conversion bytes → texture DearPyGui passe par Pillow pour
décoder l'image et produire un buffer RGBA brut.
"""

from __future__ import annotations


class ImageViewer:
    """Composant d'affichage d'image DearPyGui avec zoom.

    Args:
        parent: Tag DearPyGui du conteneur parent.
        tag: Tag unique pour ce widget (auto-généré si absent).
    """

    def __init__(
        self,
        parent: str | int,
        tag: str | None = None,
    ) -> None:
        self._parent = parent
        self._tag = tag or f"image_viewer_{id(self)}"
        self._texture_tag: str | None = None
        self._zoom: float = 1.0

    def build(self) -> None:
        """Crée les éléments DearPyGui du viewer dans le parent."""
        raise NotImplementedError  # TODO — Sprint 4

    def set_image(self, image_bytes: bytes) -> None:
        """Charge et affiche une nouvelle image.

        Args:
            image_bytes: Contenu brut de l'image (tout format Pillow).
        """
        raise NotImplementedError  # TODO — Sprint 4

    def fit_to_window(self) -> None:
        """Ajuste le zoom pour que l'image remplisse le conteneur."""
        raise NotImplementedError  # TODO — Sprint 4

    def set_zoom(self, factor: float) -> None:
        """Définit le niveau de zoom.

        Args:
            factor: Facteur de zoom (1.0 = taille originale).
        """
        raise NotImplementedError  # TODO — Sprint 4
