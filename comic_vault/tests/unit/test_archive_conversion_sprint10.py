"""Tests unitaires Sprint 10 pour conversion d'archives CBZ <-> CB7."""

from __future__ import annotations

from pathlib import Path

import pytest

from comic_vault.core.archive import UnsupportedFormatError, open_archive
from comic_vault.core.archive_conversion import convert_archive


def _fixture(name: str) -> Path:
    return Path(__file__).resolve().parents[1] / "fixtures" / name


class TestArchiveConversion:
    """Tests de conversion entre formats d'archives supportés."""

    def test_convert_cbz_to_cb7_preserves_pages_and_metadata(self, tmp_path: Path) -> None:
        source = _fixture("minimal.cbz")
        destination = tmp_path / "out.cb7"

        result = convert_archive(source, destination)

        assert result == destination
        with open_archive(destination) as archive:
            assert archive.page_count == 2
            metadata = archive.get_metadata()
            assert metadata is not None
            assert metadata.title == "Fixture Minimal"

    def test_convert_cb7_to_cbz_preserves_pages_and_metadata(self, tmp_path: Path) -> None:
        source = _fixture("minimal.cb7")
        destination = tmp_path / "out.cbz"

        result = convert_archive(source, destination)

        assert result == destination
        with open_archive(destination) as archive:
            assert archive.page_count == 2
            metadata = archive.get_metadata()
            assert metadata is not None
            assert metadata.title == "Fixture Minimal"

    def test_convert_rejects_unsupported_destination(self, tmp_path: Path) -> None:
        source = _fixture("minimal.cbz")

        with pytest.raises(UnsupportedFormatError):
            convert_archive(source, tmp_path / "out.cbr")

    def test_convert_fails_if_destination_exists(self, tmp_path: Path) -> None:
        source = _fixture("minimal.cbz")
        destination = tmp_path / "exists.cb7"
        destination.write_bytes(b"already-there")

        with pytest.raises(FileExistsError):
            convert_archive(source, destination)
