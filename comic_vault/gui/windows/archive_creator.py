"""Assistant de création d'archive CBZ pour la GUI Sprint 5."""

from __future__ import annotations

from pathlib import Path

from comic_vault.core.formats.cbz import CbzWriter
from comic_vault.core.metadata import ComicInfo

_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tiff", ".tif"}


class ArchiveCreator:
    """Crée un fichier CBZ depuis un répertoire d'images."""

    def create_from_directory(
        self,
        source_directory: Path,
        destination: Path,
        metadata: ComicInfo | None,
    ) -> None:
        """Crée une archive CBZ en triant alphanumériquement les images.

        Args:
            source_directory: Répertoire source contenant les images.
            destination: Fichier `.cbz` de destination.
            metadata: Métadonnées optionnelles.
        """
        if not source_directory.exists() or not source_directory.is_dir():
            raise FileNotFoundError(f"Répertoire introuvable: {source_directory}")

        image_paths = sorted(
            [
                path
                for path in source_directory.iterdir()
                if path.is_file() and path.suffix.lower() in _IMAGE_EXTENSIONS
            ],
            key=lambda path: path.name,
        )

        if not image_paths:
            raise ValueError("Aucune image trouvée dans le répertoire source")

        CbzWriter.create(image_paths=image_paths, metadata=metadata, destination=destination)
