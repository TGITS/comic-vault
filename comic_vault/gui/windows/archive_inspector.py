"""Inspection de contenu d'archive pour la GUI Sprint 5."""

from __future__ import annotations

from comic_vault.core.archive import Archive
from comic_vault.core.image_ops import get_image_info


class ArchiveInspector:
    """Construit une vue exploitable des pages d'une archive ouverte."""

    def inspect(self, archive: Archive) -> list[dict[str, object]]:
        """Retourne les propriétés de chaque page dans l'ordre de lecture.

        Args:
            archive: Archive ouverte à inspecter.

        Returns:
            Liste d'objets contenant les propriétés de page.
        """
        page_names = archive.list_pages()
        details: list[dict[str, object]] = []

        for index, page_name in enumerate(page_names):
            image_bytes = archive.get_page(index)
            info = get_image_info(image_bytes)
            details.append(
                {
                    "index": index,
                    "name": page_name,
                    "format": info["format"],
                    "width": info["width"],
                    "height": info["height"],
                    "size_bytes": info["size_bytes"],
                }
            )

        return details
