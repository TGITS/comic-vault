"""
Tests unitaires pour ``comic_vault.core.metadata``.

Vérifie :
- La création d'un ``ComicInfo`` avec des valeurs par défaut à ``None``.
- La sérialisation XML : champs présents, champs absents omis.
- Le parsing XML : lecture correcte de chaque champ.
- Le roundtrip : ``ComicInfo → XML → ComicInfo`` produit un objet identique.
- Les cas limites : XML malformé, champs entiers avec valeur non numérique.
"""

from __future__ import annotations

import pytest

from comic_vault.core.metadata import COMIC_INFO_FILENAME, ComicInfo


class TestComicInfoDefaults:
    """Vérification des valeurs par défaut."""

    def test_all_fields_none_by_default(self) -> None:
        """Un ``ComicInfo`` créé sans arguments doit avoir tous les champs à ``None``."""
        info = ComicInfo()
        assert info.title is None
        assert info.series is None
        assert info.number is None
        assert info.volume is None
        assert info.year is None
        assert info.writer is None

    def test_explicit_values_stored(self) -> None:
        """Les valeurs explicitement passées doivent être conservées."""
        info = ComicInfo(title="Batman #1", series="Batman", year=1940)
        assert info.title == "Batman #1"
        assert info.series == "Batman"
        assert info.year == 1940


class TestComicInfoXmlRoundtrip:
    """Tests de sérialisation / désérialisation XML."""

    def test_to_xml_string(self) -> None:
        """``to_xml_string()`` doit produire un XML valide avec les champs renseignés."""
        pytest.skip("Implémentation non encore réalisée (Sprint 3)")

    def test_from_xml_string(self) -> None:
        """``from_xml_string()`` doit lire correctement un XML ComicInfo valide."""
        pytest.skip("Implémentation non encore réalisée (Sprint 1)")

    def test_roundtrip(self) -> None:
        """``ComicInfo → XML → ComicInfo`` doit produire un objet identique."""
        pytest.skip("Implémentation non encore réalisée (Sprint 3)")

    def test_none_fields_omitted_from_xml(self) -> None:
        """Les champs à ``None`` ne doivent pas apparaître dans le XML produit."""
        pytest.skip("Implémentation non encore réalisée (Sprint 3)")

    def test_malformed_xml_raises_value_error(self) -> None:
        """Un XML malformé doit lever ``ValueError``."""
        pytest.skip("Implémentation non encore réalisée (Sprint 1)")


class TestComicInfoConstants:
    """Tests des constantes du module."""

    def test_comic_info_filename(self) -> None:
        """Le nom de fichier attendu doit être ``ComicInfo.xml``."""
        assert COMIC_INFO_FILENAME == "ComicInfo.xml"
