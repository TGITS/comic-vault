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

import tempfile
from pathlib import Path

import py7zr

from comic_vault.core.archive import Archive, ArchiveError
from comic_vault.core.metadata import COMIC_INFO_FILENAME, ComicInfo

_IMAGE_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tiff", ".tif"})


class Cb7Archive(Archive):
    """Lecteur d'archives au format CB7 (7-Zip).

    Args:
        path: Chemin vers le fichier ``.cb7``.

    Raises:
        ArchiveError: Si le fichier n'est pas une archive 7z valide.
    """

    def __init__(self, path: Path) -> None:
        super().__init__(path)
        self._archive: py7zr.SevenZipFile | None = None
        self._pages: list[str] = []

    def open(self) -> None:
        """Ouvre l'archive 7z et indexe les pages.

        Raises:
            ArchiveError: Si le fichier est corrompu ou illisible.
        """
        if self._is_open:
            return

        try:
            self._archive = py7zr.SevenZipFile(self.path, "r")
            self._pages = sorted(
                [
                    name
                    for name in self._archive.getnames()
                    if Path(name).suffix.lower() in _IMAGE_EXTENSIONS
                ]
            )
            self._is_open = True
        except FileNotFoundError as exc:
            raise ArchiveError(f"Archive introuvable: {self.path}") from exc
        except Exception as exc:
            raise ArchiveError(f"Archive CB7 invalide: {self.path}") from exc

    def close(self) -> None:
        """Ferme l'archive 7z."""
        if self._archive is not None:
            self._archive.close()
        self._archive = None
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
        if not self._is_open or self._archive is None:
            raise ArchiveError("Archive non ouverte")

        try:
            page_name = self._pages[index]
        except IndexError as exc:
            raise IndexError(f"Index de page invalide: {index}") from exc

        return self._read_member(page_name)

    def get_metadata(self) -> ComicInfo | None:
        """Lit ``ComicInfo.xml`` depuis l'archive 7z.

        Returns:
            ``ComicInfo`` si présent et valide, ``None`` sinon.
        """
        if not self._is_open or self._archive is None:
            raise ArchiveError("Archive non ouverte")

        try:
            names = self._archive.getnames()
        except Exception as exc:
            raise ArchiveError("Impossible de lister le contenu de l'archive") from exc

        if COMIC_INFO_FILENAME not in names:
            return None

        try:
            metadata_bytes = self._read_member(COMIC_INFO_FILENAME)
        except ArchiveError:
            return None

        try:
            return ComicInfo.from_xml_string(metadata_bytes.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return None

    def _read_member(self, member_name: str) -> bytes:
        """Lit un membre de l'archive 7z et retourne ses bytes."""
        if not self._is_open:
            raise ArchiveError("Archive non ouverte")

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            try:
                with py7zr.SevenZipFile(self.path, "r") as archive:
                    archive.extract(path=temp_path, targets=[member_name])
            except Exception as exc:
                raise ArchiveError(f"Impossible de lire le membre: {member_name}") from exc

            extracted_file = temp_path / member_name
            if not extracted_file.exists():
                raise ArchiveError(f"Membre introuvable dans l'archive: {member_name}")

            return extracted_file.read_bytes()


class Cb7Writer:
    """Créateur d'archives CB7 à partir de pages déjà encodées en bytes."""

    @classmethod
    def create(
        cls,
        page_names: list[str],
        page_bytes: list[bytes],
        metadata: ComicInfo | None,
        destination: Path,
    ) -> None:
        """Crée une archive CB7 depuis des pages et métadonnées optionnelles.

        Args:
            page_names: Noms des pages (ordre de lecture conservé).
            page_bytes: Contenus binaires des pages.
            metadata: Métadonnées optionnelles à sérialiser.
            destination: Fichier CB7 à créer.

        Raises:
            FileExistsError: Si la destination existe déjà.
            ValueError: Si le nombre de noms et de pages diffère.
            ArchiveError: En cas d'erreur d'écriture d'archive.
        """
        if destination.exists():
            raise FileExistsError(f"Le fichier existe déjà: {destination}")

        if len(page_names) != len(page_bytes):
            raise ValueError("page_names et page_bytes doivent avoir la même longueur")

        destination.parent.mkdir(parents=True, exist_ok=True)

        try:
            with py7zr.SevenZipFile(destination, "w") as archive:
                for name, content in zip(page_names, page_bytes, strict=True):
                    archive.writestr(content, Path(name).name)

                if metadata is not None:
                    archive.writestr(metadata.to_xml_string().encode("utf-8"), COMIC_INFO_FILENAME)
        except Exception as exc:
            raise ArchiveError(f"Impossible de créer l'archive CB7: {destination}") from exc
