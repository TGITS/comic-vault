"""
Éditeur de métadonnées ComicInfo.

Formulaire DearPyGui permettant de visualiser et modifier les
métadonnées d'une archive ouverte. Les modifications sont sauvegardées
dans ``ComicInfo.xml`` via ``CbzWriter.update_metadata()``.
"""

from __future__ import annotations

from pathlib import Path

from comic_vault.core.formats.cbz import CbzWriter
from comic_vault.core.metadata import ComicInfo
from comic_vault.core.metadata_enrichment import MetadataEnricher
from comic_vault.gui.app import AppState


class MetadataEditor:
    """Fenêtre d'édition des métadonnées ComicInfo.

    Args:
        state: État global de l'application.
    """

    TAG = "metadata_editor"

    def __init__(self, state: AppState) -> None:
        self._state = state
        self._is_built = False
        self._draft: dict[str, str] = {}

    def build(self) -> None:
        """Crée le formulaire DearPyGui d'édition des métadonnées.

        Pré-remplit les champs depuis ``state.current_metadata`` si disponible.
        """
        self._is_built = True
        self.populate()

    def populate(self) -> dict[str, str]:
        """Remplit les champs du formulaire avec les métadonnées courantes."""
        metadata = self._state.current_metadata or ComicInfo()
        self._draft = {
            "title": metadata.title or "",
            "series": metadata.series or "",
            "number": metadata.number or "",
            "writer": metadata.writer or "",
            "summary": metadata.summary or "",
        }
        return self._draft.copy()

    def set_draft(self, values: dict[str, str]) -> None:
        """Injecte un brouillon de champs avant sauvegarde."""
        self._draft.update(values)

    def _on_save(self) -> None:
        """Callback : sauvegarde les métadonnées dans l'archive."""
        archive = self._state.current_archive
        if archive is None:
            raise RuntimeError("Aucune archive courante")

        archive_path: Path = archive.path
        if archive_path.suffix.lower() != ".cbz":
            raise ValueError("La sauvegarde de métadonnées est supportée sur CBZ uniquement")

        metadata = ComicInfo(
            title=self._draft.get("title") or None,
            series=self._draft.get("series") or None,
            number=self._draft.get("number") or None,
            writer=self._draft.get("writer") or None,
            summary=self._draft.get("summary") or None,
        )

        CbzWriter.update_metadata(archive_path, metadata)
        self._state.current_metadata = metadata

    def _on_cancel(self) -> None:
        """Callback : annule les modifications et ferme l'éditeur."""
        self.populate()

    def enrich_from_comicvine(self, enricher: MetadataEnricher, query: str) -> ComicInfo | None:
        """Enrichit les métadonnées courantes puis met à jour le draft local."""
        current = self._state.current_metadata or ComicInfo()
        enriched = enricher.enrich(current, query)
        self._state.current_metadata = enriched
        self.populate()
        return enriched
