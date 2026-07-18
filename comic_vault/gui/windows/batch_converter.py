"""Conversion en lot des pages d'une archive avec suivi de progression."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory

from comic_vault.core.archive import Archive
from comic_vault.core.formats.cbz import CbzWriter
from comic_vault.core.image_ops import batch_convert

_EXTENSION_BY_FORMAT = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp",
}


@dataclass
class BatchConversionResult:
    """Résultat d'une conversion en lot pilotée depuis la GUI."""

    total_pages: int
    converted_pages: int
    progress: list[tuple[int, int]] = field(default_factory=list)


class BatchConverter:
    """Orchestre la conversion d'une archive vers une nouvelle archive CBZ."""

    def convert_archive(
        self,
        archive: Archive,
        destination: Path,
        target_format: str,
        quality: int,
    ) -> BatchConversionResult:
        """Convertit toutes les pages de l'archive puis écrit un nouveau CBZ.

        Args:
            archive: Archive source ouverte.
            destination: Chemin du CBZ de destination.
            target_format: Format cible (`JPEG`, `PNG`, `WEBP`).
            quality: Qualité de conversion (1-100).

        Returns:
            Résultat avec progression et nombre de pages converties.
        """
        page_names = archive.list_pages()
        source_images = [archive.get_page(index) for index in range(len(page_names))]
        normalized_format = target_format.strip().upper()
        extension = _EXTENSION_BY_FORMAT.get(normalized_format)
        if extension is None:
            raise ValueError(f"Format cible non supporté: {target_format}")

        progress_calls: list[tuple[int, int]] = []

        def _progress(current: int, total: int) -> None:
            progress_calls.append((current, total))

        converted_images = batch_convert(
            images=source_images,
            target_format=normalized_format,
            quality=quality,
            progress_callback=_progress,
        )

        with TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            image_paths: list[Path] = []

            for index, image_bytes in enumerate(converted_images, start=1):
                image_path = tmp_path / f"{index:03}{extension}"
                image_path.write_bytes(image_bytes)
                image_paths.append(image_path)

            CbzWriter.create(
                image_paths=image_paths,
                metadata=archive.get_metadata(),
                destination=destination,
            )

        return BatchConversionResult(
            total_pages=len(page_names),
            converted_pages=len(converted_images),
            progress=progress_calls,
        )
