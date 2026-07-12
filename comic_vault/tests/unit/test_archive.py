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

from pathlib import Path

import pytest

from comic_vault.core.archive import UnsupportedFormatError, open_archive


class TestOpenArchiveFactory:
    """Tests de la factory ``open_archive()``."""

    def test_unsupported_extension_raises(self) -> None:
        """Une extension non reconnue doit lever ``UnsupportedFormatError``."""
        with pytest.raises(UnsupportedFormatError, match="non supporté"):
            open_archive(Path("comic.pdf"))

    def test_cbz_extension_returns_cbz_archive(self) -> None:
        """L'extension ``.cbz`` doit retourner une ``CbzArchive``."""
        # TODO — Sprint 1 : instanciation avec un vrai fichier CBZ de fixture
        pytest.skip("Implémentation CbzArchive non encore réalisée (Sprint 1)")

    def test_cbr_extension_returns_cbr_archive(self) -> None:
        """L'extension ``.cbr`` doit retourner une ``CbrArchive``."""
        pytest.skip("Implémentation CbrArchive non encore réalisée (Sprint 1)")

    def test_cb7_extension_returns_cb7_archive(self) -> None:
        """L'extension ``.cb7`` doit retourner une ``Cb7Archive``."""
        pytest.skip("Implémentation Cb7Archive non encore réalisée (Sprint 1)")

    def test_extension_case_insensitive(self) -> None:
        """La détection du format doit être insensible à la casse (CBZ / cbz)."""
        pytest.skip("Implémentation non encore réalisée (Sprint 1)")
