"""
Test d'intégration : roundtrip CBZ (créer → lire → vérifier).

Scénario :
1. Générer des images PNG en mémoire (pas de fichiers sur disque).
2. Créer un CBZ avec ``CbzWriter.create()`` et des métadonnées.
3. Relire l'archive avec ``CbzArchive``.
4. Vérifier que les pages et les métadonnées sont identiques.

Ce test valide l'intégralité du pipeline ``core/`` sans GUI.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from comic_vault.core.formats.cbz import CbzArchive, CbzWriter
from comic_vault.core.metadata import ComicInfo


def _create_test_png(destination: Path, color: str = "blue") -> Path:
    """Crée un fichier PNG minimal dans un répertoire temporaire."""
    image = Image.new("RGB", (2, 2), color)
    image.save(destination, format="PNG")
    return destination


class TestCbzRoundtrip:
    """Test d'intégration du cycle créer → lire → vérifier pour CBZ."""

    def test_create_and_read_pages(self, tmp_path: Path) -> None:
        """Un CBZ créé avec N images doit être relisible avec N pages."""
        page_1 = _create_test_png(tmp_path / "002.png", color="red")
        page_2 = _create_test_png(tmp_path / "001.png", color="green")
        destination = tmp_path / "sample.cbz"

        CbzWriter.create([page_1, page_2], metadata=None, destination=destination)

        with CbzArchive(destination) as archive:
            pages = archive.list_pages()
            assert len(pages) == 2
            assert pages == ["001.png", "002.png"]
            assert archive.get_page(0).startswith(b"\x89PNG")

    def test_metadata_preserved(self, tmp_path: Path) -> None:
        """Les métadonnées écrites dans le CBZ doivent être relisibles à l'identique."""
        page_1 = _create_test_png(tmp_path / "001.png")
        destination = tmp_path / "metadata.cbz"
        metadata = ComicInfo(title="Roundtrip", series="Integration", page_count=1)

        CbzWriter.create([page_1], metadata=metadata, destination=destination)

        with CbzArchive(destination) as archive:
            loaded = archive.get_metadata()

        assert loaded is not None
        assert loaded.title == "Roundtrip"
        assert loaded.series == "Integration"
        assert loaded.page_count == 1

    def test_page_order_preserved(self, tmp_path: Path) -> None:
        """L'ordre des pages doit correspondre au tri alphanumérique des noms."""
        page_1 = _create_test_png(tmp_path / "010.png", color="yellow")
        page_2 = _create_test_png(tmp_path / "002.png", color="purple")
        page_3 = _create_test_png(tmp_path / "001.png", color="orange")
        destination = tmp_path / "order.cbz"

        CbzWriter.create([page_1, page_2, page_3], metadata=None, destination=destination)

        with CbzArchive(destination) as archive:
            pages = archive.list_pages()

        assert pages == ["001.png", "002.png", "010.png"]

    def test_update_metadata_in_place(self, tmp_path: Path) -> None:
        """``CbzWriter.update_metadata()`` doit modifier le CBZ existant sans le recréer."""
        page_1 = _create_test_png(tmp_path / "001.png")
        destination = tmp_path / "update.cbz"

        CbzWriter.create([page_1], metadata=ComicInfo(title="Old"), destination=destination)

        with CbzArchive(destination) as archive:
            old_page = archive.get_page(0)

        CbzWriter.update_metadata(destination, ComicInfo(title="New", writer="Team"))

        with CbzArchive(destination) as archive:
            pages = archive.list_pages()
            new_page = archive.get_page(0)
            metadata = archive.get_metadata()

        assert pages == ["001.png"]
        assert new_page == old_page
        assert metadata is not None
        assert metadata.title == "New"
        assert metadata.writer == "Team"
