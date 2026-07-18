"""Service d'enrichissement de métadonnées via ComicVine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from comic_vault.core.comicvine import ComicVineIssue
from comic_vault.core.metadata import ComicInfo


class ComicVineSearchClient(Protocol):
    """Contrat minimal d'un client capable de rechercher une issue ComicVine."""

    def search_first_issue(self, query: str) -> ComicVineIssue | None:
        """Retourne la première issue correspondant à la requête."""


@dataclass
class MetadataEnricher:
    """Fusionne des données ComicVine dans une instance ``ComicInfo`` locale."""

    client: ComicVineSearchClient

    def enrich(self, metadata: ComicInfo, query: str) -> ComicInfo:
        """Retourne des métadonnées enrichies à partir d'une requête ComicVine.

        Règle de fusion:
        - les valeurs déjà renseignées localement restent prioritaires
        - seules les valeurs manquantes sont complétées par l'API
        """
        normalized = query.strip()
        if not normalized:
            raise ValueError("query vide")

        issue = self.client.search_first_issue(normalized)
        if issue is None:
            return metadata

        return ComicInfo(
            title=metadata.title or issue.title,
            series=metadata.series or issue.series,
            number=metadata.number or issue.issue_number,
            volume=metadata.volume,
            summary=metadata.summary or issue.summary,
            year=metadata.year or issue.year,
            month=metadata.month or issue.month,
            writer=metadata.writer or issue.writer,
            penciller=metadata.penciller,
            inker=metadata.inker,
            colorist=metadata.colorist,
            letterer=metadata.letterer,
            publisher=metadata.publisher or issue.publisher,
            genre=metadata.genre,
            language_iso=metadata.language_iso,
            page_count=metadata.page_count,
        )
