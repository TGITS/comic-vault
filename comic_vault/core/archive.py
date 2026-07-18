"""
Interface abstraite pour les archives de comics numériques.

Ce module définit la classe de base ``Archive`` que toutes les
implémentations concrètes (CBZ, CBR, CB7) doivent respecter.

Pattern utilisé : Template Method — les opérations communes
(context manager, page_count) sont implémentées ici ; les
opérations spécifiques au format sont des méthodes abstraites.

Exemple d'utilisation::

    from comic_vault.core.formats.cbz import CbzArchive
    from pathlib import Path

    with CbzArchive(Path("batman.cbz")) as archive:
        print(f"{archive.page_count} pages")
        page_bytes = archive.get_page(0)

Voir aussi :
    ``comic_vault.core.formats`` pour les implémentations concrètes.
    ``open_archive()`` pour instancier le bon type selon l'extension.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from types import TracebackType

from comic_vault.core.metadata import ComicInfo


class ArchiveError(Exception):
    """Erreur générique lors de la manipulation d'une archive."""


class UnsupportedFormatError(ArchiveError):
    """Le format de l'archive n'est pas supporté par l'application."""


class DependencyError(ArchiveError):
    """Une dépendance externe requise est absente (ex : unrar pour CBR)."""


class Archive(ABC):
    """Interface abstraite commune à tous les formats d'archives de comics.

    Les sous-classes concrètes implémentent les méthodes abstraites pour
    chaque format (CBZ, CBR, CB7). La gestion de contexte et ``page_count``
    sont fournis par cette classe de base.

    Args:
        path: Chemin vers le fichier archive sur le disque.

    Raises:
        ArchiveError: Si le fichier ne peut pas être ouvert ou lu.
        UnsupportedFormatError: Si le format n'est pas reconnu.
    """

    def __init__(self, path: Path) -> None:
        self._path = path
        self._is_open = False

    @property
    def path(self) -> Path:
        """Chemin du fichier archive."""
        return self._path

    @property
    def is_open(self) -> bool:
        """``True`` si l'archive est actuellement ouverte."""
        return self._is_open

    @property
    def page_count(self) -> int:
        """Nombre de pages (images) dans l'archive."""
        return len(self.list_pages())

    @abstractmethod
    def open(self) -> None:
        """Ouvre l'archive et prépare la lecture.

        Doit être appelé avant toute autre opération.
        Préférer l'utilisation du context manager (``with``).

        Raises:
            ArchiveError: Si le fichier est corrompu ou illisible.
        """

    @abstractmethod
    def close(self) -> None:
        """Ferme l'archive et libère les ressources."""

    @abstractmethod
    def list_pages(self) -> list[str]:
        """Retourne la liste ordonnée des noms de fichiers d'images.

        L'ordre alphanumérique des noms détermine l'ordre des pages.

        Returns:
            Liste des noms de fichiers, triée par ordre de lecture.

        Raises:
            ArchiveError: Si l'archive n'est pas ouverte.
        """

    @abstractmethod
    def get_page(self, index: int) -> bytes:
        """Retourne le contenu brut (bytes) d'une page.

        Args:
            index: Index de la page (0-based).

        Returns:
            Contenu de l'image en bytes (JPEG, PNG, etc.).

        Raises:
            IndexError: Si ``index`` est hors de la plage valide.
            ArchiveError: Si l'archive n'est pas ouverte ou la page est illisible.
        """

    @abstractmethod
    def get_metadata(self) -> ComicInfo | None:
        """Lit et retourne les métadonnées ComicInfo.xml de l'archive.

        Returns:
            Un objet ``ComicInfo`` si le fichier ``ComicInfo.xml`` est présent
            et valide, ``None`` sinon. L'absence de métadonnées n'est pas
            une erreur.

        Raises:
            ArchiveError: Si l'archive n'est pas ouverte.
        """

    def __enter__(self) -> Archive:
        """Ouvre l'archive pour utilisation dans un bloc ``with``."""
        self.open()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Ferme l'archive en sortie de bloc ``with``."""
        self.close()


def open_archive(path: Path) -> Archive:
    """Instancie et retourne l'implémentation ``Archive`` adaptée au format.

    Sélectionne l'implémentation selon l'extension du fichier :
    ``.cbz`` → ``CbzArchive``, ``.cbr`` → ``CbrArchive``,
    ``.cb7`` → ``Cb7Archive``.

    Args:
        path: Chemin vers le fichier archive.

    Returns:
        Instance concrète de ``Archive`` correspondant au format.

    Raises:
        UnsupportedFormatError: Si l'extension n'est pas reconnue.

    Example::

        archive = open_archive(Path("my_comic.cbz"))
        with archive:
            print(archive.page_count)
    """
    # Import différé pour éviter les imports circulaires
    from comic_vault.core.formats.cb7 import Cb7Archive
    from comic_vault.core.formats.cbr import CbrArchive
    from comic_vault.core.formats.cbz import CbzArchive

    suffix = path.suffix.strip().lower()
    dispatch: dict[str, type[Archive]] = {
        ".cbz": CbzArchive,
        ".cbr": CbrArchive,
        ".cb7": Cb7Archive,
    }

    archive_class = dispatch.get(suffix)
    if archive_class is None:
        raise UnsupportedFormatError(
            f"Format non supporté : '{suffix}'. Formats acceptés : {', '.join(dispatch.keys())}"
        )

    return archive_class(path)
