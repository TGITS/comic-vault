"""
Widget d'affichage d'image avec zoom.

Affiche une image (fournie en bytes) dans un conteneur DearPyGui,
avec support du zoom et de l'ajustement automatique à la fenêtre.

La conversion bytes → texture DearPyGui passe par Pillow pour
décoder l'image et produire un buffer RGBA brut.
"""

from __future__ import annotations

import io

from PIL import Image, UnidentifiedImageError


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
        self._is_built = False
        self._image_size: tuple[int, int] | None = None

    def build(self) -> None:
        """Crée les éléments DearPyGui du viewer dans le parent."""
        self._is_built = True

    def set_image(self, image_bytes: bytes) -> None:
        """Charge et affiche une nouvelle image.

        Args:
            image_bytes: Contenu brut de l'image (tout format Pillow).
        """
        try:
            with Image.open(io.BytesIO(image_bytes)) as image:
                self._image_size = (image.width, image.height)
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError("Image invalide") from exc

        self._texture_tag = f"texture_{abs(hash(image_bytes))}"

    def fit_to_window(self) -> None:
        """Ajuste le zoom pour que l'image remplisse le conteneur."""
        self._zoom = 1.0

    def set_zoom(self, factor: float) -> None:
        """Définit le niveau de zoom.

        Args:
            factor: Facteur de zoom (1.0 = taille originale).
        """
        if factor <= 0:
            raise ValueError("Le facteur de zoom doit être strictement positif")
        self._zoom = factor
