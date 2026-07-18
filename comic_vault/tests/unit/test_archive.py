"""
Tests unitaires pour ``comic_vault.core.archive``.

Vérifie :
- La factory ``open_archive()`` dispatch correctement selon l'extension.
- ``UnsupportedFormatError`` est levée pour les extensions inconnues.
- Le context manager ouvre et ferme l'archive correctement.
- ``page_count`` délègue bien à ``list_pages()``.

Ces tests utilisent des doubles (mocks) pour les implémentations concrètes,
car les formats réels sont testés dans leurs propres fichiers de tests.
"""

from __future__ import annotations

import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from comic_vault.core.archive import DependencyError, UnsupportedFormatError, open_archive
from comic_vault.core.formats import cbr as cbr_module
from comic_vault.core.formats.cb7 import Cb7Archive
from comic_vault.core.formats.cbr import CbrArchive
from comic_vault.core.formats.cbz import CbzArchive


def _fixtures_dir() -> Path:
    """Retourne le répertoire des fixtures de test de manière robuste."""
    return Path(__file__).resolve().parents[1] / "fixtures"


class TestArchiveFixtures:
    """Tests de présence et de structure des fixtures CBZ minimales."""

    def test_minimal_cbz_fixture_exists(self) -> None:
        """La fixture ``minimal.cbz`` doit exister."""
        fixture = _fixtures_dir() / "minimal.cbz"
        assert fixture.exists(), f"Fixture manquante: {fixture}"

    def test_no_metadata_cbz_fixture_exists(self) -> None:
        """La fixture ``no_metadata.cbz`` doit exister."""
        fixture = _fixtures_dir() / "no_metadata.cbz"
        assert fixture.exists(), f"Fixture manquante: {fixture}"

    def test_minimal_cbz_contains_two_images_and_metadata(self) -> None:
        """``minimal.cbz`` doit contenir 2 images et ``ComicInfo.xml``."""
        fixture = _fixtures_dir() / "minimal.cbz"

        with zipfile.ZipFile(fixture, "r") as archive:
            names = archive.namelist()

        image_files = [name for name in names if name.lower().endswith((".png", ".jpg", ".jpeg"))]
        assert len(image_files) == 2
        assert "ComicInfo.xml" in names

    def test_no_metadata_cbz_contains_two_images_without_metadata(self) -> None:
        """``no_metadata.cbz`` doit contenir 2 images sans ``ComicInfo.xml``."""
        fixture = _fixtures_dir() / "no_metadata.cbz"

        with zipfile.ZipFile(fixture, "r") as archive:
            names = archive.namelist()

        image_files = [name for name in names if name.lower().endswith((".png", ".jpg", ".jpeg"))]
        assert len(image_files) == 2
        assert "ComicInfo.xml" not in names

    def test_minimal_cb7_fixture_exists(self) -> None:
        """La fixture ``minimal.cb7`` doit exister."""
        fixture = _fixtures_dir() / "minimal.cb7"
        assert fixture.exists(), f"Fixture manquante: {fixture}"


class TestOpenArchiveFactory:
    """Tests de la factory ``open_archive()``."""

    def test_unsupported_extension_raises(self) -> None:
        """Une extension non reconnue doit lever ``UnsupportedFormatError``."""
        with pytest.raises(UnsupportedFormatError, match="non supporté"):
            open_archive(Path("comic.pdf"))

    def test_cbz_extension_returns_cbz_archive(self) -> None:
        """L'extension ``.cbz`` doit retourner une ``CbzArchive``."""
        archive = open_archive(Path("comic.cbz"))
        assert isinstance(archive, CbzArchive)

    def test_cbr_extension_returns_cbr_archive(self) -> None:
        """L'extension ``.cbr`` doit retourner une ``CbrArchive``."""
        archive = open_archive(Path("comic.cbr"))
        assert isinstance(archive, CbrArchive)

    def test_cb7_extension_returns_cb7_archive(self) -> None:
        """L'extension ``.cb7`` doit retourner une ``Cb7Archive``."""
        archive = open_archive(Path("comic.cb7"))
        assert isinstance(archive, Cb7Archive)

    def test_extension_case_insensitive(self) -> None:
        """La détection du format doit être insensible à la casse (CBZ / cbz)."""
        archive = open_archive(Path("comic.CBZ"))
        assert isinstance(archive, CbzArchive)

    def test_extension_with_trailing_spaces_is_supported(self) -> None:
        """Une extension valide suivie d'espaces doit rester supportée."""
        archive = open_archive(Path("comic.CBZ   "))
        assert isinstance(archive, CbzArchive)


class TestCbzArchiveReading:
    """Tests de lecture CBZ avec les fixtures minimales."""

    def test_list_pages_returns_sorted_images(self) -> None:
        """``list_pages()`` doit retourner les images triées dans l'ordre de lecture."""
        fixture = _fixtures_dir() / "minimal.cbz"

        with CbzArchive(fixture) as archive:
            pages = archive.list_pages()

        assert pages == ["001.png", "002.png"]

    def test_get_page_returns_image_bytes(self) -> None:
        """``get_page()`` doit retourner les bytes de l'image demandée."""
        fixture = _fixtures_dir() / "minimal.cbz"

        with CbzArchive(fixture) as archive:
            first_page = archive.get_page(0)

        # Signature PNG
        assert first_page.startswith(b"\x89PNG\r\n\x1a\n")

    def test_get_page_out_of_range_raises_index_error(self) -> None:
        """Un index de page invalide doit lever ``IndexError``."""
        fixture = _fixtures_dir() / "minimal.cbz"

        with CbzArchive(fixture) as archive:
            with pytest.raises(IndexError):
                archive.get_page(99)

    def test_get_metadata_returns_comicinfo_when_present(self) -> None:
        """``get_metadata()`` retourne un ``ComicInfo`` si ``ComicInfo.xml`` existe."""
        fixture = _fixtures_dir() / "minimal.cbz"

        with CbzArchive(fixture) as archive:
            metadata = archive.get_metadata()

        assert metadata is not None
        assert metadata.title == "Fixture Minimal"
        assert metadata.series == "Fixture Series"
        assert metadata.page_count == 2

    def test_get_metadata_returns_none_when_missing(self) -> None:
        """``get_metadata()`` retourne ``None`` si ``ComicInfo.xml`` est absent."""
        fixture = _fixtures_dir() / "no_metadata.cbz"

        with CbzArchive(fixture) as archive:
            metadata = archive.get_metadata()

        assert metadata is None


class TestCb7ArchiveReading:
    """Tests de lecture CB7 avec fixture minimale."""

    def test_list_pages_returns_sorted_images(self) -> None:
        """``list_pages()`` doit retourner les pages triées."""
        fixture = _fixtures_dir() / "minimal.cb7"

        with Cb7Archive(fixture) as archive:
            pages = archive.list_pages()

        assert pages == ["001.png", "002.png"]

    def test_get_page_returns_image_bytes(self) -> None:
        """``get_page()`` doit retourner les bytes de l'image demandée."""
        fixture = _fixtures_dir() / "minimal.cb7"

        with Cb7Archive(fixture) as archive:
            first_page = archive.get_page(0)

        assert first_page.startswith(b"\x89PNG\r\n\x1a\n")

    def test_get_page_out_of_range_raises_index_error(self) -> None:
        """Un index de page invalide doit lever ``IndexError``."""
        fixture = _fixtures_dir() / "minimal.cb7"

        with Cb7Archive(fixture) as archive:
            with pytest.raises(IndexError):
                archive.get_page(99)

    def test_get_metadata_returns_comicinfo_when_present(self) -> None:
        """``get_metadata()`` retourne un ``ComicInfo`` si ``ComicInfo.xml`` existe."""
        fixture = _fixtures_dir() / "minimal.cb7"

        with Cb7Archive(fixture) as archive:
            metadata = archive.get_metadata()

        assert metadata is not None
        assert metadata.title == "Fixture Minimal"
        assert metadata.series == "Fixture Series"
        assert metadata.page_count == 2


class TestCbrArchiveReading:
    """Tests de lecture CBR avec mode dégradé contrôlé."""

    def test_open_raises_dependency_error_when_unrar_missing(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Sans binaire unrar, ``open()`` doit lever ``DependencyError``."""
        monkeypatch.setattr(cbr_module.shutil, "which", lambda _: None)

        archive = CbrArchive(Path("dummy.cbr"))
        with pytest.raises(DependencyError):
            archive.open()

    def test_list_pages_returns_sorted_images(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """``list_pages()`` doit trier et filtrer les images d'une archive CBR."""

        class FakeRarFile:
            def __init__(self, _path: Path) -> None:
                self._names = ["b.txt", "002.png", "001.png", "ComicInfo.xml"]

            def namelist(self) -> list[str]:
                return self._names

            def read(self, _name: str) -> bytes:
                return b""

            def close(self) -> None:
                return None

        monkeypatch.setattr(cbr_module.shutil, "which", lambda _: "unrar")
        monkeypatch.setattr(
            cbr_module,
            "rarfile",
            SimpleNamespace(RarFile=FakeRarFile, Error=Exception),
        )

        archive = CbrArchive(Path("fake.cbr"))
        archive.open()
        assert archive.list_pages() == ["001.png", "002.png"]
        archive.close()

    def test_get_page_returns_image_bytes(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """``get_page()`` retourne les bytes de la page demandée."""

        class FakeRarFile:
            def __init__(self, _path: Path) -> None:
                self._payload = {
                    "001.png": b"\x89PNG\r\n\x1a\nfirst",
                    "002.png": b"\x89PNG\r\n\x1a\nsecond",
                }

            def namelist(self) -> list[str]:
                return ["001.png", "002.png"]

            def read(self, name: str) -> bytes:
                return self._payload[name]

            def close(self) -> None:
                return None

        monkeypatch.setattr(cbr_module.shutil, "which", lambda _: "unrar")
        monkeypatch.setattr(
            cbr_module,
            "rarfile",
            SimpleNamespace(RarFile=FakeRarFile, Error=Exception),
        )

        archive = CbrArchive(Path("fake.cbr"))
        archive.open()
        assert archive.get_page(0).startswith(b"\x89PNG\r\n\x1a\n")
        archive.close()

    def test_get_metadata_returns_comicinfo_when_present(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """``get_metadata()`` retourne un ``ComicInfo`` si présent dans l'archive."""

        class FakeRarFile:
            def __init__(self, _path: Path) -> None:
                self._meta = b"""<?xml version='1.0' encoding='utf-8'?>
<ComicInfo>
  <Title>Fixture CBR</Title>
  <Series>Fixture CBR Series</Series>
  <PageCount>2</PageCount>
</ComicInfo>
"""

            def namelist(self) -> list[str]:
                return ["001.png", "002.png", "ComicInfo.xml"]

            def read(self, name: str) -> bytes:
                if name == "ComicInfo.xml":
                    return self._meta
                return b"\x89PNG\r\n\x1a\n"

            def close(self) -> None:
                return None

        monkeypatch.setattr(cbr_module.shutil, "which", lambda _: "unrar")
        monkeypatch.setattr(
            cbr_module,
            "rarfile",
            SimpleNamespace(RarFile=FakeRarFile, Error=Exception),
        )

        archive = CbrArchive(Path("fake.cbr"))
        archive.open()
        metadata = archive.get_metadata()
        archive.close()

        assert metadata is not None
        assert metadata.title == "Fixture CBR"
        assert metadata.series == "Fixture CBR Series"
        assert metadata.page_count == 2
