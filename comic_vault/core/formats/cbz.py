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

from comic_vault.core.archive import Archive, ArchiveError
from comic_vault.core.metadata import COMIC_INFO_FILENAME, ComicInfo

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
        if self._is_open:
            return

        try:
            self._zip = zipfile.ZipFile(self.path, "r")
            self._pages = sorted(
                [
                    name
                    for name in self._zip.namelist()
                    if Path(name).suffix.lower() in _IMAGE_EXTENSIONS
                ]
            )
            self._is_open = True
        except FileNotFoundError as exc:
            raise ArchiveError(f"Archive introuvable: {self.path}") from exc
        except zipfile.BadZipFile as exc:
            raise ArchiveError(f"Archive CBZ invalide: {self.path}") from exc

    def close(self) -> None:
        """Ferme le fichier ZIP et libère les ressources."""
        if self._zip is not None:
            self._zip.close()
        self._zip = None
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
        """Lit et retourne le contenu brut de la page à l'index donné.

        Args:
            index: Index 0-based de la page.

        Raises:
            IndexError: Si ``index`` est hors plage.
            ArchiveError: Si l'archive n'est pas ouverte ou la page est corrompue.
        """
        if not self._is_open or self._zip is None:
            raise ArchiveError("Archive non ouverte")

        try:
            page_name = self._pages[index]
        except IndexError as exc:
            raise IndexError(f"Index de page invalide: {index}") from exc

        try:
            return self._zip.read(page_name)
        except KeyError as exc:
            raise ArchiveError(f"Page introuvable dans l'archive: {page_name}") from exc
        except OSError as exc:
            raise ArchiveError(f"Impossible de lire la page: {page_name}") from exc

    def get_metadata(self) -> ComicInfo | None:
        """Lit ``ComicInfo.xml`` depuis l'archive et retourne les métadonnées.

        Returns:
            ``ComicInfo`` si le fichier est présent et valide, ``None`` sinon.

        Raises:
            ArchiveError: Si l'archive n'est pas ouverte.
        """
        if not self._is_open or self._zip is None:
            raise ArchiveError("Archive non ouverte")

        if COMIC_INFO_FILENAME not in self._zip.namelist():
            return None

        try:
            metadata_bytes = self._zip.read(COMIC_INFO_FILENAME)
        except KeyError:
            return None
        except OSError as exc:
            raise ArchiveError("Impossible de lire ComicInfo.xml") from exc

        try:
            return ComicInfo.from_xml_string(metadata_bytes.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return None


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
        if destination.exists():
            raise FileExistsError(f"Le fichier existe déjà: {destination}")

        for image_path in image_paths:
            if not image_path.exists():
                raise FileNotFoundError(f"Image introuvable: {image_path}")

        destination.parent.mkdir(parents=True, exist_ok=True)

        try:
            with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                for image_path in image_paths:
                    archive.write(image_path, arcname=image_path.name)

                if metadata is not None:
                    archive.writestr(COMIC_INFO_FILENAME, metadata.to_xml_string())
        except OSError as exc:
            raise ArchiveError(f"Impossible de créer l'archive CBZ: {destination}") from exc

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
        if not archive_path.exists():
            raise FileNotFoundError(f"Archive introuvable: {archive_path}")

        tmp_archive = archive_path.with_suffix(f"{archive_path.suffix}.tmp")

        try:
            with zipfile.ZipFile(archive_path, "r") as source:
                with zipfile.ZipFile(tmp_archive, "w", compression=zipfile.ZIP_DEFLATED) as target:
                    for zip_info in source.infolist():
                        if zip_info.filename == COMIC_INFO_FILENAME:
                            continue
                        target.writestr(zip_info, source.read(zip_info.filename))

                    target.writestr(COMIC_INFO_FILENAME, metadata.to_xml_string())
        except zipfile.BadZipFile as exc:
            if tmp_archive.exists():
                tmp_archive.unlink()
            raise ArchiveError(f"Archive CBZ invalide: {archive_path}") from exc
        except OSError as exc:
            if tmp_archive.exists():
                tmp_archive.unlink()
            raise ArchiveError(
                f"Impossible de mettre à jour les métadonnées: {archive_path}"
            ) from exc

        tmp_archive.replace(archive_path)
