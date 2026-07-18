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

import shutil
from pathlib import Path
from typing import Protocol, cast

try:
    import rarfile as _rarfile  # type: ignore[import-untyped]
except ImportError:
    _rarfile = None

from comic_vault.core.archive import Archive, ArchiveError, DependencyError
from comic_vault.core.metadata import COMIC_INFO_FILENAME, ComicInfo

rarfile = _rarfile

_IMAGE_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tiff", ".tif"})


class _RarReader(Protocol):
    """Contrat minimal utilisé au runtime pour lire une archive RAR."""

    def namelist(self) -> list[str]:
        """Retourne les noms des entrées de l'archive."""

    def read(self, name: str) -> bytes:
        """Retourne le contenu brut d'une entrée."""

    def close(self) -> None:
        """Ferme l'archive."""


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
        self._rar: _RarReader | None = None
        self._pages: list[str] = []

    def open(self) -> None:
        """Ouvre l'archive RAR et indexe les pages.

        Raises:
            DependencyError: Si ``rarfile`` ou ``unrar`` est absent.
            ArchiveError: Si le fichier est corrompu ou illisible.
        """
        if self._is_open:
            return

        if rarfile is None:
            raise DependencyError("Dépendance manquante: installer le package 'rarfile'")

        if shutil.which("unrar") is None:
            raise DependencyError("Binaire manquant: 'unrar' requis pour lire les archives CBR")

        try:
            self._rar = cast(_RarReader, rarfile.RarFile(self.path))
            self._pages = sorted(
                [
                    name
                    for name in self._rar.namelist()
                    if Path(name).suffix.lower() in _IMAGE_EXTENSIONS
                ]
            )
            self._is_open = True
        except FileNotFoundError as exc:
            raise ArchiveError(f"Archive introuvable: {self.path}") from exc
        except rarfile.Error as exc:
            raise ArchiveError(f"Archive CBR invalide: {self.path}") from exc

    def close(self) -> None:
        """Ferme l'archive RAR."""
        if self._rar is not None:
            self._rar.close()
        self._rar = None
        self._pages = []
        self._is_open = False

    def list_pages(self) -> list[str]:
        """Retourne les noms d'images triés alphabétiquement.

        Raises:
            ArchiveError: Si l'archive n'est pas ouverte.
        """
        if not self._is_open:
            raise ArchiveError("Archive non ouverte")
        return self._pages.copy()

    def get_page(self, index: int) -> bytes:
        """Lit et retourne le contenu brut d'une page.

        Args:
            index: Index 0-based de la page.

        Raises:
            IndexError: Si ``index`` est hors plage.
            ArchiveError: Si la page est illisible.
        """
        if not self._is_open or self._rar is None:
            raise ArchiveError("Archive non ouverte")

        try:
            page_name = self._pages[index]
        except IndexError as exc:
            raise IndexError(f"Index de page invalide: {index}") from exc

        try:
            return bytes(self._rar.read(page_name))
        except KeyError as exc:
            raise ArchiveError(f"Page introuvable dans l'archive: {page_name}") from exc
        except Exception as exc:
            raise ArchiveError(f"Impossible de lire la page: {page_name}") from exc

    def get_metadata(self) -> ComicInfo | None:
        """Lit ``ComicInfo.xml`` depuis l'archive RAR.

        Returns:
            ``ComicInfo`` si présent et valide, ``None`` sinon.
        """
        if not self._is_open or self._rar is None:
            raise ArchiveError("Archive non ouverte")

        names = self._rar.namelist()
        if COMIC_INFO_FILENAME not in names:
            return None

        try:
            metadata_bytes = self._rar.read(COMIC_INFO_FILENAME)
        except Exception:
            return None

        try:
            return ComicInfo.from_xml_string(metadata_bytes.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return None
