"""Services de conversion d'archives entre formats supportés."""

from __future__ import annotations

import zipfile
from pathlib import Path

from comic_vault.core.archive import UnsupportedFormatError, open_archive
from comic_vault.core.formats.cb7 import Cb7Writer
from comic_vault.core.metadata import COMIC_INFO_FILENAME, ComicInfo


def convert_archive(source: Path, destination: Path) -> Path:
    """Convertit une archive source vers le format de destination.

    Formats supportés en destination : ``.cbz`` et ``.cb7``.

    Args:
        source: Archive source (`.cbz`, `.cb7`, `.cbr`).
        destination: Archive de destination à créer (`.cbz` ou `.cb7`).

    Returns:
        Le chemin de destination.

    Raises:
        FileExistsError: Si le fichier destination existe déjà.
        UnsupportedFormatError: Si l'extension destination n'est pas supportée.
    """
    if destination.exists():
        raise FileExistsError(f"Le fichier existe déjà: {destination}")

    destination_suffix = destination.suffix.lower()
    if destination_suffix not in {".cbz", ".cb7"}:
        raise UnsupportedFormatError(
            f"Format d'export non supporté: '{destination_suffix}'. "
            "Formats acceptés: .cbz, .cb7"
        )

    with open_archive(source) as archive:
        page_names = archive.list_pages()
        page_bytes = [archive.get_page(index) for index in range(len(page_names))]
        metadata = archive.get_metadata()

    if destination_suffix == ".cbz":
        _write_cbz(page_names, page_bytes, metadata, destination)
    else:
        Cb7Writer.create(page_names, page_bytes, metadata, destination)

    return destination


def _write_cbz(
    page_names: list[str],
    page_bytes: list[bytes],
    metadata: ComicInfo | None,
    destination: Path,
) -> None:
    """Écrit une archive CBZ à partir de pages déjà chargées en mémoire."""
    destination.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in zip(page_names, page_bytes, strict=True):
            archive.writestr(Path(name).name, content)

        if metadata is not None:
            archive.writestr(COMIC_INFO_FILENAME, metadata.to_xml_string())
