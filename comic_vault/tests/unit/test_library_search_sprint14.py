"""Tests RED Sprint 14 pour la recherche et les filtres de bibliotheque."""

from __future__ import annotations

from pathlib import Path

from comic_vault.core.library import LibraryEntry, LibraryRepository, LibraryService


def _entry(
    archive_path: str,
    archive_type: str,
    file_name: str,
    indexed_at: str,
    title: str | None,
    series: str | None,
) -> LibraryEntry:
    return LibraryEntry(
        archive_path=Path(archive_path),
        archive_type=archive_type,
        file_name=file_name,
        file_size=1024,
        title=title,
        series=series,
        indexed_at=indexed_at,
    )


class TestLibrarySearchRepository:
    """Specifie les comportements attendus de recherche/filtres SQL."""

    def test_search_entries_filters_by_archive_type(self, tmp_path: Path) -> None:
        repository = LibraryRepository(tmp_path / "library.sqlite")
        repository.upsert_entries(
            [
                _entry(
                    "/tmp/a.cbz",
                    "cbz",
                    "A.cbz",
                    "2025-01-01T10:00:00+00:00",
                    "Alpha",
                    "Hero",
                ),
                _entry(
                    "/tmp/b.cb7",
                    "cb7",
                    "B.cb7",
                    "2025-01-02T10:00:00+00:00",
                    "Beta",
                    "Hero",
                ),
                _entry(
                    "/tmp/c.cbr",
                    "cbr",
                    "C.cbr",
                    "2025-01-03T10:00:00+00:00",
                    "Gamma",
                    "Villain",
                ),
            ]
        )

        result = repository.search_entries(archive_type="cbz")

        assert [entry.archive_type for entry in result] == ["cbz"]

    def test_search_entries_filters_by_year_and_text(self, tmp_path: Path) -> None:
        repository = LibraryRepository(tmp_path / "library.sqlite")
        repository.upsert_entries(
            [
                _entry(
                    "/tmp/hero-2024.cbz",
                    "cbz",
                    "hero-2024.cbz",
                    "2024-07-01T11:00:00+00:00",
                    "Hero One",
                    "Legends",
                ),
                _entry(
                    "/tmp/hero-2025.cbz",
                    "cbz",
                    "hero-2025.cbz",
                    "2025-07-01T11:00:00+00:00",
                    "Hero Two",
                    "Legends",
                ),
                _entry(
                    "/tmp/villain-2025.cbz",
                    "cbz",
                    "villain-2025.cbz",
                    "2025-08-01T11:00:00+00:00",
                    "Villain",
                    "Shadows",
                ),
            ]
        )

        result = repository.search_entries(query="hero", year=2025)

        assert [entry.file_name for entry in result] == ["hero-2025.cbz"]

    def test_search_entries_supports_sorting(self, tmp_path: Path) -> None:
        repository = LibraryRepository(tmp_path / "library.sqlite")
        repository.upsert_entries(
            [
                _entry("/tmp/c.cbz", "cbz", "C.cbz", "2025-01-03T09:00:00+00:00", "C", None),
                _entry("/tmp/a.cbz", "cbz", "A.cbz", "2025-01-01T09:00:00+00:00", "A", None),
                _entry("/tmp/b.cbz", "cbz", "B.cbz", "2025-01-02T09:00:00+00:00", "B", None),
            ]
        )

        by_name = repository.search_entries(sort_by="file_name", descending=False)
        by_date_desc = repository.search_entries(sort_by="indexed_at", descending=True)

        assert [entry.file_name for entry in by_name] == ["A.cbz", "B.cbz", "C.cbz"]
        assert [entry.file_name for entry in by_date_desc] == ["C.cbz", "B.cbz", "A.cbz"]


class TestLibrarySearchService:
    """Specifie la delegation de recherche via le service applicatif."""

    def test_search_library_delegates_to_repository(self, tmp_path: Path) -> None:
        repository = LibraryRepository(tmp_path / "library.sqlite")
        repository.upsert_entries(
            [
                _entry(
                    "/tmp/alpha.cbz",
                    "cbz",
                    "alpha.cbz",
                    "2025-01-01T10:00:00+00:00",
                    "Alpha",
                    "Saga",
                ),
                _entry(
                    "/tmp/beta.cb7",
                    "cb7",
                    "beta.cb7",
                    "2025-01-02T10:00:00+00:00",
                    "Beta",
                    "Saga",
                ),
            ]
        )

        service = LibraryService(scanner=object(), repository=repository)

        result = service.search_library(query="alpha", archive_type="cbz")

        assert [entry.file_name for entry in result] == ["alpha.cbz"]
