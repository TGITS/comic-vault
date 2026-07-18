"""Tests Sprint 7 pour l'enrichissement de métadonnées via ComicVine."""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from comic_vault.core.metadata import ComicInfo
from comic_vault.core.metadata_enrichment import MetadataEnricher
from comic_vault.gui.app import AppState
from comic_vault.gui.windows.metadata_editor import MetadataEditor


@dataclass(frozen=True)
class _FakeIssue:
    title: str | None = None
    series: str | None = None
    issue_number: str | None = None
    summary: str | None = None
    writer: str | None = None
    publisher: str | None = None
    year: int | None = None
    month: int | None = None


class _FakeClient:
    def __init__(self, issue: _FakeIssue | None) -> None:
        self._issue = issue
        self.queries: list[str] = []

    def search_first_issue(self, query: str) -> _FakeIssue | None:
        self.queries.append(query)
        return self._issue


class TestMetadataEnricher:
    """Tests core de fusion de métadonnées ComicVine."""

    def test_enrich_fills_missing_fields_without_overwriting_existing(self) -> None:
        """Les champs absents sont remplis, les champs déjà saisis restent prioritaires."""
        initial = ComicInfo(series="Manual Series", writer="Manual Writer")
        client = _FakeClient(
            _FakeIssue(
                title="Issue Title",
                series="API Series",
                issue_number="12",
                summary="Issue summary",
                writer="API Writer",
                publisher="Image",
                year=2024,
                month=9,
            )
        )
        enricher = MetadataEnricher(client=client)

        enriched = enricher.enrich(initial, query="Saga #12")

        assert enriched.title == "Issue Title"
        assert enriched.series == "Manual Series"
        assert enriched.number == "12"
        assert enriched.summary == "Issue summary"
        assert enriched.writer == "Manual Writer"
        assert enriched.publisher == "Image"
        assert enriched.year == 2024
        assert enriched.month == 9
        assert client.queries == ["Saga #12"]

    def test_enrich_returns_original_when_no_result(self) -> None:
        """Sans résultat API, l'enrichissement ne modifie pas les données locales."""
        initial = ComicInfo(title="Local", series="MySeries")
        enricher = MetadataEnricher(client=_FakeClient(None))

        enriched = enricher.enrich(initial, query="unknown")

        assert enriched == initial

    @pytest.mark.parametrize("query", ["", "   "])
    def test_enrich_rejects_empty_query(self, query: str) -> None:
        """Une requête vide est invalide."""
        enricher = MetadataEnricher(client=_FakeClient(None))

        with pytest.raises(ValueError):
            enricher.enrich(ComicInfo(), query=query)


class TestMetadataEditorComicVineIntegration:
    """Tests GUI de branchement de l'enrichissement dans l'éditeur."""

    def test_enrich_from_comicvine_updates_draft_and_state(self) -> None:
        """L'éditeur applique l'enrichissement puis reflète les champs dans son draft."""
        state = AppState(current_metadata=ComicInfo(series="Manual Series"))
        editor = MetadataEditor(state)
        client = _FakeClient(
            _FakeIssue(
                title="Issue Title",
                series="API Series",
                issue_number="3",
                summary="Summary",
            )
        )
        enricher = MetadataEnricher(client=client)

        result = editor.enrich_from_comicvine(enricher=enricher, query="Saga #3")

        assert result is not None
        assert state.current_metadata is not None
        assert state.current_metadata.title == "Issue Title"
        assert state.current_metadata.series == "Manual Series"
        assert editor.populate()["title"] == "Issue Title"
        assert editor.populate()["series"] == "Manual Series"
        assert editor.populate()["number"] == "3"
        assert client.queries == ["Saga #3"]
