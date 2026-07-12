"""
Implémentation du format CBZ (Comic Book ZIP).

Le format CBZ est une archive ZIP contenant :
- Des images (JPEG, PNG, WebP, …) triées alphabétiquement
- Optionnellement un fichier ``ComicInfo.xml`` à la racine

C'est le format le plus courant et le plus simple, reposant sur
la bibliothèque standard ``zipfile`` sans dépendance externe.

Classes :
    CbzArchive: Lecture d'un fichier CBZ existant.
    CbzWriter:  Création et modification d'archives CBZ.

Exemple::

    from pathlib import Path
    from comic_vault.core.formats.cbz import CbzArchive, CbzWriter
    from comic_vault.core.metadata import ComicInfo

    # Lecture
    with CbzArchive(Path("batman.cbz")) as arc:
        info = arc.get_metadata()
        page0 = arc.get_page(0)

    # Création
    images = [Path("scan_001.jpg"), Path("scan_002.jpg")]
    meta = ComicInfo(title="Batman #1", series="Batman", year=1940)
    CbzWriter.create(images, meta, Path("batman_001.cbz"))
"""

from __future__ import annotations

import zipfile
from pathlib import Path

from comic_vault.core.archive import Archive
from comic_vault.core.metadata import ComicInfo

# Extensions d'images acceptées à l'intérieur d'une archive
_IMAGE_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tiff", ".tif"})


class CbzArchive(Archive):
    """Lecteur d'archives au format CBZ (ZIP).

    Args:
        path: Chemin vers le fichier ``.cbz``.

    Raises:
        ArchiveError: Si le fichier n'est pas un ZIP valide à l'ouverture.
    """

    def __init__(self, path: Path) -> None:
        super().__init__(path)
        self._zip: zipfile.ZipFile | None = None
        self._pages: list[str] = []

    def open(self) -> None:
        """Ouvre l'archive ZIP et indexe les pages.

        Raises:
            ArchiveError: Si le fichier n'existe pas ou n'est pas un ZIP valide.
        """
        raise NotImplementedError  # TODO — Sprint 1

    def close(self) -> None:
        """Ferme le fichier ZIP et libère les ressources."""
        raise NotImplementedError  # TODO — Sprint 1

    def list_pages(self) -> list[str]:
        """Retourne les noms d'images triés alphabétiquement.

        Raises:
            ArchiveError: Si l'archive n'est pas ouverte.
        """
        raise NotImplementedError  # TODO — Sprint 1

    def get_page(self, index: int) -> bytes:
        """Lit et retourne le contenu brut de la page à l'index donné.

        Args:
            index: Index 0-based de la page.

        Raises:
            IndexError: Si ``index`` est hors plage.
            ArchiveError: Si l'archive n'est pas ouverte ou la page est corrompue.
        """
        raise NotImplementedError  # TODO — Sprint 1

    def get_metadata(self) -> ComicInfo | None:
        """Lit ``ComicInfo.xml`` depuis l'archive et retourne les métadonnées.

        Returns:
            ``ComicInfo`` si le fichier est présent et valide, ``None`` sinon.

        Raises:
            ArchiveError: Si l'archive n'est pas ouverte.
        """
        raise NotImplementedError  # TODO — Sprint 1


class CbzWriter:
    """Créateur et modificateur d'archives CBZ.

    Toutes les méthodes sont des méthodes de classe (pas d'état interne).
    """

    @classmethod
    def create(
        cls,
        image_paths: list[Path],
        metadata: ComicInfo | None,
        destination: Path,
    ) -> None:
        """Crée une nouvelle archive CBZ depuis une liste d'images.

        Les images sont ajoutées dans l'ordre de la liste.
        Si ``metadata`` est fourni, un ``ComicInfo.xml`` est généré
        et inclus à la racine de l'archive.

        Args:
            image_paths: Chemins vers les images à inclure.
            metadata: Métadonnées optionnelles à écrire dans ``ComicInfo.xml``.
            destination: Chemin du fichier CBZ à créer.

        Raises:
            FileExistsError: Si ``destination`` existe déjà.
            FileNotFoundError: Si une image de ``image_paths`` est introuvable.
            ArchiveError: En cas d'erreur d'écriture ZIP.
        """
        raise NotImplementedError  # TODO — Sprint 3

    @classmethod
    def update_metadata(
        cls,
        archive_path: Path,
        metadata: ComicInfo,
    ) -> None:
        """Met à jour ou crée ``ComicInfo.xml`` dans une archive CBZ existante.

        L'archive n'est pas recréée entièrement : seul ``ComicInfo.xml``
        est ajouté ou remplacé (opération en place sur le ZIP).

        Args:
            archive_path: Chemin vers le fichier ``.cbz`` existant.
            metadata: Nouvelles métadonnées à écrire.

        Raises:
            FileNotFoundError: Si ``archive_path`` n'existe pas.
            ArchiveError: Si le fichier n'est pas un ZIP valide.
        """
        raise NotImplementedError  # TODO — Sprint 3
