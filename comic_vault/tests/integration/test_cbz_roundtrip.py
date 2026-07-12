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

import pytest


def _create_test_png(color: str = "blue") -> Path:
    """Crée un fichier PNG minimal dans un répertoire temporaire."""
    # TODO — Sprint 3 : à implémenter avec tempfile.NamedTemporaryFile
    pytest.skip("Implémentation non encore réalisée (Sprint 3)")


class TestCbzRoundtrip:
    """Test d'intégration du cycle créer → lire → vérifier pour CBZ."""

    def test_create_and_read_pages(self, tmp_path: Path) -> None:
        """Un CBZ créé avec N images doit être relisible avec N pages."""
        pytest.skip("Implémentation non encore réalisée (Sprint 3)")

    def test_metadata_preserved(self, tmp_path: Path) -> None:
        """Les métadonnées écrites dans le CBZ doivent être relisibles à l'identique."""
        pytest.skip("Implémentation non encore réalisée (Sprint 3)")

    def test_page_order_preserved(self, tmp_path: Path) -> None:
        """L'ordre des pages doit correspondre au tri alphanumérique des noms."""
        pytest.skip("Implémentation non encore réalisée (Sprint 3)")

    def test_update_metadata_in_place(self, tmp_path: Path) -> None:
        """``CbzWriter.update_metadata()`` doit modifier le CBZ existant sans le recréer."""
        pytest.skip("Implémentation non encore réalisée (Sprint 3)")
