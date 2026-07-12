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
        pytest.skip("Implémentation non encore réalisée (Sprint 2)")

    def test_unsupported_format_raises(self) -> None:
        """Un format de sortie non supporté doit lever une erreur."""
        pytest.skip("Implémentation non encore réalisée (Sprint 2)")

    def test_invalid_quality_raises(self) -> None:
        """Une qualité hors de [1, 100] doit lever ``ValueError``."""
        pytest.skip("Implémentation non encore réalisée (Sprint 2)")

    def test_invalid_bytes_raises(self) -> None:
        """Des bytes non décodables doivent lever ``ImageOpsError``."""
        pytest.skip("Implémentation non encore réalisée (Sprint 2)")


class TestResize:
    """Tests de ``image_ops.resize()``."""

    def test_resize_respects_max_dimensions(self) -> None:
        """L'image redimensionnée doit tenir dans max_width × max_height."""
        pytest.skip("Implémentation non encore réalisée (Sprint 2)")

    def test_resize_keeps_aspect_ratio(self) -> None:
        """Avec ``keep_aspect_ratio=True``, le ratio d'aspect doit être conservé."""
        pytest.skip("Implémentation non encore réalisée (Sprint 2)")

    def test_resize_smaller_than_original(self) -> None:
        """Si l'image est déjà plus petite, elle ne doit pas être agrandie."""
        pytest.skip("Implémentation non encore réalisée (Sprint 2)")


class TestGenerateThumbnail:
    """Tests de ``image_ops.generate_thumbnail()``."""

    def test_thumbnail_is_jpeg(self) -> None:
        """Le thumbnail produit doit être encodé en JPEG."""
        pytest.skip("Implémentation non encore réalisée (Sprint 2)")

    def test_thumbnail_fits_in_size(self) -> None:
        """Le thumbnail doit tenir dans les dimensions spécifiées."""
        pytest.skip("Implémentation non encore réalisée (Sprint 2)")


class TestGetImageInfo:
    """Tests de ``image_ops.get_image_info()``."""

    def test_returns_correct_format(self) -> None:
        """Le champ ``format`` doit correspondre au format de l'image."""
        pytest.skip("Implémentation non encore réalisée (Sprint 2)")

    def test_returns_correct_dimensions(self) -> None:
        """Les champs ``width`` et ``height`` doivent correspondre à l'image."""
        pytest.skip("Implémentation non encore réalisée (Sprint 2)")
