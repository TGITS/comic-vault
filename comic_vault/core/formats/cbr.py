"""
Implémentation du format CBR (Comic Book RAR) — Lecture seule.

Le format CBR est une archive RAR. La lecture nécessite la bibliothèque
``rarfile`` et, sur la plupart des systèmes, le binaire ``unrar`` dans le PATH.

**Attention** : le format RAR étant propriétaire, aucune écriture CBR
n'est supportée. Pour créer des archives, utiliser le format CBZ.

Dépendances système :
    - ``rarfile`` (``uv add rarfile``)
    - ``unrar`` binaire (https://www.rarlab.com/rar_add.htm)

Exemple::

    from pathlib import Path
    from comic_vault.core.formats.cbr import CbrArchive

    with CbrArchive(Path("xmen.cbr")) as arc:
        print(arc.page_count)
        page0 = arc.get_page(0)
"""

from __future__ import annotations

from pathlib import Path

from comic_vault.core.archive import Archive
from comic_vault.core.metadata import ComicInfo


class CbrArchive(Archive):
    """Lecteur d'archives au format CBR (RAR) — lecture seule.

    Args:
        path: Chemin vers le fichier ``.cbr``.

    Raises:
        DependencyError: Si la bibliothèque ``rarfile`` ou le binaire
            ``unrar`` ne sont pas disponibles.
        ArchiveError: Si le fichier n'est pas un RAR valide à l'ouverture.
    """

    def __init__(self, path: Path) -> None:
        super().__init__(path)
        self._rar: object | None = None  # rarfile.RarFile au runtime
        self._pages: list[str] = []

    def open(self) -> None:
        """Ouvre l'archive RAR et indexe les pages.

        Raises:
            DependencyError: Si ``rarfile`` ou ``unrar`` est absent.
            ArchiveError: Si le fichier est corrompu ou illisible.
        """
        raise NotImplementedError  # TODO — Sprint 1

    def close(self) -> None:
        """Ferme l'archive RAR."""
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
        """Lit ``ComicInfo.xml`` depuis l'archive RAR.

        Returns:
            ``ComicInfo`` si présent et valide, ``None`` sinon.
        """
        raise NotImplementedError  # TODO — Sprint 1
