"""
Tests unitaires pour ``comic_vault.core.image_ops``.

Vérifie :
- ``convert_format()`` produit des bytes dans le bon format.
- ``resize()`` respecte les dimensions maximales et le ratio.
- ``generate_thumbnail()`` produit un JPEG de taille correcte.
- ``get_image_info()`` retourne les bonnes métadonnées d'image.
- ``batch_convert()`` appelle le callback de progression.
- Les cas d'erreur : bytes invalides, format non supporté.

Les tests utilisent de vraies images générées par Pillow (pas de fichiers
sur disque), pour être rapides et sans dépendances externes.
"""

from __future__ import annotations

import io

import pytest
from PIL import Image

from comic_vault.core.image_ops import (
    ImageOpsError,
    batch_convert,
    convert_format,
    generate_thumbnail,
    get_image_info,
    resize,
)


def _make_png_bytes(width: int = 100, height: int = 150, color: str = "red") -> bytes:
    """Génère un PNG minimal en mémoire pour les tests."""
    buf = io.BytesIO()
    img = Image.new("RGB", (width, height), color)
    img.save(buf, format="PNG")
    return buf.getvalue()


class TestConvertFormat:
    """Tests de ``image_ops.convert_format()``."""

    def test_png_to_jpeg(self) -> None:
        """La conversion PNG → JPEG doit produire des bytes JPEG valides."""
        raw_png = _make_png_bytes()

        converted = convert_format(raw_png, target_format="JPEG", quality=85)

        with Image.open(io.BytesIO(converted)) as img:
            assert img.format == "JPEG"

    def test_unsupported_format_raises(self) -> None:
        """Un format de sortie non supporté doit lever une erreur."""
        raw_png = _make_png_bytes()
        with pytest.raises(ImageOpsError):
            convert_format(raw_png, target_format="BMP")

    def test_invalid_quality_raises(self) -> None:
        """Une qualité hors de [1, 100] doit lever ``ValueError``."""
        raw_png = _make_png_bytes()
        with pytest.raises(ValueError):
            convert_format(raw_png, target_format="JPEG", quality=0)

    def test_invalid_bytes_raises(self) -> None:
        """Des bytes non décodables doivent lever ``ImageOpsError``."""
        with pytest.raises(ImageOpsError):
            convert_format(b"not-an-image", target_format="JPEG")


class TestResize:
    """Tests de ``image_ops.resize()``."""

    def test_resize_respects_max_dimensions(self) -> None:
        """L'image redimensionnée doit tenir dans max_width × max_height."""
        raw_png = _make_png_bytes(width=400, height=600)
        resized = resize(raw_png, max_width=200, max_height=300)

        with Image.open(io.BytesIO(resized)) as img:
            assert img.width <= 200
            assert img.height <= 300

    def test_resize_keeps_aspect_ratio(self) -> None:
        """Avec ``keep_aspect_ratio=True``, le ratio d'aspect doit être conservé."""
        raw_png = _make_png_bytes(width=200, height=100)
        resized = resize(raw_png, max_width=100, max_height=100, keep_aspect_ratio=True)

        with Image.open(io.BytesIO(resized)) as img:
            assert img.size == (100, 50)

    def test_resize_smaller_than_original(self) -> None:
        """Si l'image est déjà plus petite, elle ne doit pas être agrandie."""
        raw_png = _make_png_bytes(width=100, height=100)
        resized = resize(raw_png, max_width=1000, max_height=1000)

        with Image.open(io.BytesIO(resized)) as img:
            assert img.size == (100, 100)


class TestGenerateThumbnail:
    """Tests de ``image_ops.generate_thumbnail()``."""

    def test_thumbnail_is_jpeg(self) -> None:
        """Le thumbnail produit doit être encodé en JPEG."""
        raw_png = _make_png_bytes()
        thumb = generate_thumbnail(raw_png, size=(50, 50))

        with Image.open(io.BytesIO(thumb)) as img:
            assert img.format == "JPEG"

    def test_thumbnail_fits_in_size(self) -> None:
        """Le thumbnail doit tenir dans les dimensions spécifiées."""
        raw_png = _make_png_bytes(width=300, height=400)
        thumb = generate_thumbnail(raw_png, size=(120, 120))

        with Image.open(io.BytesIO(thumb)) as img:
            assert img.width <= 120
            assert img.height <= 120


class TestGetImageInfo:
    """Tests de ``image_ops.get_image_info()``."""

    def test_returns_correct_format(self) -> None:
        """Le champ ``format`` doit correspondre au format de l'image."""
        raw_png = _make_png_bytes()
        info = get_image_info(raw_png)
        assert info["format"] == "PNG"

    def test_returns_correct_dimensions(self) -> None:
        """Les champs ``width`` et ``height`` doivent correspondre à l'image."""
        raw_png = _make_png_bytes(width=123, height=456)
        info = get_image_info(raw_png)
        assert info["width"] == 123
        assert info["height"] == 456


class TestBatchConvert:
    """Tests de ``image_ops.batch_convert()``."""

    def test_batch_convert_calls_progress_callback(self) -> None:
        """Le callback de progression doit être appelé pour chaque image convertie."""
        images = [_make_png_bytes(), _make_png_bytes(color="blue")]
        progress_calls: list[tuple[int, int]] = []

        def progress(current: int, total: int) -> None:
            progress_calls.append((current, total))

        converted = batch_convert(images, target_format="JPEG", progress_callback=progress)

        assert len(converted) == 2
        assert progress_calls == [(1, 2), (2, 2)]
