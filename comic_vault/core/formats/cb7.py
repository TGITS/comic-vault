"""
Implémentation du format CB7 (Comic Book 7-Zip).

Le format CB7 est une archive 7-Zip. La lecture et l'écriture
utilisent la bibliothèque ``py7zr``, sans dépendance à un binaire externe.

Dépendances :
    - ``py7zr`` (``uv add py7zr``)

Classes :
    Cb7Archive: Lecture d'un fichier CB7 existant.

Exemple::

    from pathlib import Path
    from comic_vault.core.formats.cb7 import Cb7Archive

    with Cb7Archive(Path("comics.cb7")) as arc:
        print(arc.page_count)
"""

from __future__ import annotations

from pathlib import Path

from comic_vault.core.archive import Archive
from comic_vault.core.metadata import ComicInfo


class Cb7Archive(Archive):
    """Lecteur d'archives au format CB7 (7-Zip).

    Args:
        path: Chemin vers le fichier ``.cb7``.

    Raises:
        ArchiveError: Si le fichier n'est pas une archive 7z valide.
    """

    def __init__(self, path: Path) -> None:
        super().__init__(path)
        self._archive: object | None = None  # py7zr.SevenZipFile au runtime
        self._pages: list[str] = []

    def open(self) -> None:
        """Ouvre l'archive 7z et indexe les pages.

        Raises:
            ArchiveError: Si le fichier est corrompu ou illisible.
        """
        raise NotImplementedError  # TODO — Sprint 1

    def close(self) -> None:
        """Ferme l'archive 7z."""
        raise NotImplementedError  # TODO — Sprint 1

    def list_pages(self) -> list[str]:
        """Retourne les noms d'images triés alphabétiquement.

        Raises:
            ArchiveError: Si l'archive n'est pas ouverte.
        """
        raise NotImplementedError  # TODO — Sprint 1

    def get_page(self, index: int) -> bytes:
        """Lit et retourne le contenu brut d'une page.

        Args:
            index: Index 0-based de la page.

        Raises:
            IndexError: Si ``index`` est hors plage.
            ArchiveError: Si la page est illisible.
        """
        raise NotImplementedError  # TODO — Sprint 1

    def get_metadata(self) -> ComicInfo | None:
        """Lit ``ComicInfo.xml`` depuis l'archive 7z.

        Returns:
            ``ComicInfo`` si présent et valide, ``None`` sinon.
        """
        raise NotImplementedError  # TODO — Sprint 1
