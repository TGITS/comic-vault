"""Tests unitaires Sprint 5 pour les workflows GUI avancés."""

from __future__ import annotations

import io
from pathlib import Path

import pytest
from PIL import Image

from comic_vault.core.archive import Archive
from comic_vault.core.metadata import ComicInfo
from comic_vault.gui.app import AppState
from comic_vault.gui.windows.archive_creator import ArchiveCreator
from comic_vault.gui.windows.archive_inspector import ArchiveInspector
from comic_vault.gui.windows.batch_converter import BatchConverter
from comic_vault.gui.windows.metadata_editor import MetadataEditor


class FakeArchive(Archive):
    """Archive factice pour les tests GUI Sprint 5."""

    def __init__(self, path: Path, pages: list[bytes], metadata: ComicInfo | None) -> None:
        super().__init__(path)
        self._pages = pages
        self._metadata = metadata

    def open(self) -> None:
        self._is_open = True

    def close(self) -> None:
        self._is_open = False

    def list_pages(self) -> list[str]:
        if not self._is_open:
            raise RuntimeError("archive not open")
        return [f"{idx + 1:03}.png" for idx in range(len(self._pages))]

    def get_page(self, index: int) -> bytes:
        if not self._is_open:
            raise RuntimeError("archive not open")
        return self._pages[index]

    def get_metadata(self) -> ComicInfo | None:
        if not self._is_open:
            raise RuntimeError("archive not open")
        return self._metadata


def _make_png_bytes(color: str = "blue", size: tuple[int, int] = (10, 10)) -> bytes:
    """Génère des bytes PNG valides pour les tests."""
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, format="PNG")
    return buffer.getvalue()


class TestMetadataEditor:
    """Tests UC-03 : édition des métadonnées."""

    def test_populate_reads_current_metadata(self) -> None:
        """``populate()`` expose les champs éditables depuis l'état courant."""
        state = AppState(current_metadata=ComicInfo(title="Before", writer="A"))
        editor = MetadataEditor(state)

        values = editor.populate()

        assert values["title"] == "Before"
        assert values["writer"] == "A"

    def test_on_save_persists_metadata_for_cbz(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """``_on_save()`` doit appeler ``CbzWriter.update_metadata`` pour un CBZ."""
        archive = FakeArchive(
            Path("book.cbz"),
            pages=[_make_png_bytes()],
            metadata=ComicInfo(title="Old"),
        )
        archive.open()
        state = AppState(current_archive=archive, current_metadata=ComicInfo(title="Old"))
        editor = MetadataEditor(state)
        editor.set_draft({"title": "New", "series": "S"})

        calls: list[tuple[Path, str]] = []

        def fake_update(path: Path, metadata: ComicInfo) -> None:
            calls.append((path, metadata.title or ""))

        monkeypatch.setattr(
            "comic_vault.gui.windows.metadata_editor.CbzWriter.update_metadata",
            fake_update,
        )

        editor._on_save()

        assert calls == [(Path("book.cbz"), "New")]
        assert state.current_metadata is not None
        assert state.current_metadata.title == "New"


class TestArchiveInspector:
    """Tests UC-06 : inspection du contenu d'archive."""

    def test_inspect_returns_page_properties(self) -> None:
        """L'inspection retourne nom, dimensions, format et taille de chaque page."""
        archive = FakeArchive(
            Path("book.cbz"),
            pages=[_make_png_bytes(size=(11, 12)), _make_png_bytes(size=(20, 30))],
            metadata=None,
        )
        archive.open()

        inspector = ArchiveInspector()
        details = inspector.inspect(archive)

        assert len(details) == 2
        assert details[0]["name"] == "001.png"
        assert details[0]["width"] == 11
        assert details[0]["height"] == 12
        assert details[0]["format"] == "PNG"


class TestArchiveCreator:
    """Tests UC-04 : création d'archive CBZ depuis un répertoire."""

    def test_create_from_directory_sorts_images_before_write(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """La création doit trier alphanumériquement les images sources."""
        source = tmp_path / "source"
        source.mkdir()
        (source / "010.png").write_bytes(_make_png_bytes("red"))
        (source / "001.png").write_bytes(_make_png_bytes("green"))
        (source / "002.png").write_bytes(_make_png_bytes("blue"))

        captured: list[list[Path]] = []

        def fake_create(
            image_paths: list[Path],
            metadata: ComicInfo | None,
            destination: Path,
        ) -> None:
            _ = metadata
            _ = destination
            captured.append(image_paths)

        monkeypatch.setattr(
            "comic_vault.gui.windows.archive_creator.CbzWriter.create",
            fake_create,
        )

        creator = ArchiveCreator()
        creator.create_from_directory(source, tmp_path / "out.cbz", ComicInfo(title="X"))

        assert captured
        assert [path.name for path in captured[0]] == ["001.png", "002.png", "010.png"]


class TestBatchConverter:
    """Tests UC-05 : conversion en lot avec progression."""

    def test_convert_archive_tracks_progress_and_dispatches_writer(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """La conversion en lot doit propager la progression et appeler le writer CBZ."""
        archive = FakeArchive(
            Path("source.cbz"),
            pages=[_make_png_bytes("red"), _make_png_bytes("green")],
            metadata=ComicInfo(title="Src"),
        )
        archive.open()

        def fake_batch_convert(
            images: list[bytes],
            target_format: str,
            quality: int,
            progress_callback: object | None,
        ) -> list[bytes]:
            _ = target_format
            _ = quality
            assert progress_callback is not None
            callback = progress_callback
            assert callable(callback)
            for index in range(1, len(images) + 1):
                callback(index, len(images))
            return images

        captured_create_calls: list[int] = []

        def fake_create(
            image_paths: list[Path],
            metadata: ComicInfo | None,
            destination: Path,
        ) -> None:
            _ = metadata
            _ = destination
            captured_create_calls.append(len(image_paths))

        monkeypatch.setattr(
            "comic_vault.gui.windows.batch_converter.batch_convert",
            fake_batch_convert,
        )
        monkeypatch.setattr(
            "comic_vault.gui.windows.batch_converter.CbzWriter.create",
            fake_create,
        )

        converter = BatchConverter()
        result = converter.convert_archive(
            archive=archive,
            destination=tmp_path / "converted.cbz",
            target_format="JPEG",
            quality=80,
        )

        assert result.converted_pages == 2
        assert result.total_pages == 2
        assert result.progress == [(1, 2), (2, 2)]
        assert captured_create_calls == [2]
