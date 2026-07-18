"""Tests RED Sprint 6 pour la bibliothèque locale."""

from __future__ import annotations

from pathlib import Path

import pytest

from comic_vault.core.library import LibraryEntry, LibraryRepository, LibraryScanner, LibraryService


class TestLibraryScanner:
    """Spécifie le comportement de scan des archives supportées."""

    def test_scan_directory_filters_supported_extensions(self, tmp_path: Path) -> None:
        """Le scan doit conserver seulement CBZ/CB7/CBR et ignorer le reste."""
        (tmp_path / "A.cbz").write_bytes(b"a")
        (tmp_path / "B.cb7").write_bytes(b"b")
        (tmp_path / "C.cbr").write_bytes(b"c")
        (tmp_path / "ignore.txt").write_text("x", encoding="utf-8")

        scanner = LibraryScanner()
        entries = scanner.scan_directory(tmp_path)

        assert [entry.file_name for entry in entries] == ["A.cbz", "B.cb7", "C.cbr"]


class TestLibraryRepository:
    """Spécifie la persistance SQLite de la bibliothèque locale."""

    def test_upsert_then_list_returns_stable_order(self, tmp_path: Path) -> None:
        """L'index doit persister et retourner un ordre déterministe."""
        database_path = tmp_path / "library.db"
        repository = LibraryRepository(database_path)

        first = LibraryEntry(
            archive_path=tmp_path / "zeta.cbz",
            archive_type="cbz",
            file_name="zeta.cbz",
            file_size=12,
            title="Zeta",
            series=None,
            indexed_at="2026-07-18T10:00:00",
        )
        second = LibraryEntry(
            archive_path=tmp_path / "alpha.cbz",
            archive_type="cbz",
            file_name="alpha.cbz",
            file_size=10,
            title="Alpha",
            series=None,
            indexed_at="2026-07-18T10:00:01",
        )

        repository.upsert_entries([first, second])
        listed = repository.list_entries()

        assert [entry.file_name for entry in listed] == ["alpha.cbz", "zeta.cbz"]


class TestLibraryService:
    """Spécifie l'orchestration scan + index."""

    def test_scan_and_index_persists_entries(self, tmp_path: Path) -> None:
        """Le service doit chaîner scanner puis repository."""
        root = tmp_path / "comics"
        root.mkdir()
        (root / "issue-1.cbz").write_bytes(b"page")

        database_path = tmp_path / "library.db"
        scanner = LibraryScanner()
        repository = LibraryRepository(database_path)
        service = LibraryService(scanner=scanner, repository=repository)

        summary = service.scan_and_index(root)

        assert summary.scanned_files == 1
        assert summary.indexed_files == 1
        assert len(service.list_library()) == 1


@pytest.mark.parametrize("invalid_path", [Path("missing"), Path("nope") / "nested"])
def test_scan_directory_invalid_root_raises(invalid_path: Path) -> None:
    """Un chemin de scan invalide doit échouer clairement."""
    scanner = LibraryScanner()

    with pytest.raises(FileNotFoundError):
        scanner.scan_directory(invalid_path)
