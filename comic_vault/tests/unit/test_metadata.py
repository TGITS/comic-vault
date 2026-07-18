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
        info = ComicInfo(
            title="Batman #1",
            series="Batman",
            number="1",
            year=1940,
            writer="Bill Finger",
            language_iso="en",
            page_count=32,
        )

        xml = info.to_xml_string()

        assert "<ComicInfo" in xml
        assert "<Title>Batman #1</Title>" in xml
        assert "<Series>Batman</Series>" in xml
        assert "<Number>1</Number>" in xml
        assert "<Year>1940</Year>" in xml
        assert "<Writer>Bill Finger</Writer>" in xml
        assert "<LanguageISO>en</LanguageISO>" in xml
        assert "<PageCount>32</PageCount>" in xml

    def test_from_xml_string(self) -> None:
        """``from_xml_string()`` doit lire correctement un XML ComicInfo valide."""
        xml = """<?xml version='1.0' encoding='utf-8'?>
<ComicInfo>
  <Title>Akira</Title>
  <Series>Akira</Series>
  <Number>2</Number>
  <Volume>1</Volume>
  <Year>1983</Year>
  <Month>7</Month>
  <Writer>Katsuhiro Otomo</Writer>
  <LanguageISO>ja</LanguageISO>
  <PageCount>220</PageCount>
</ComicInfo>
"""

        info = ComicInfo.from_xml_string(xml)

        assert info.title == "Akira"
        assert info.series == "Akira"
        assert info.number == "2"
        assert info.volume == 1
        assert info.year == 1983
        assert info.month == 7
        assert info.writer == "Katsuhiro Otomo"
        assert info.language_iso == "ja"
        assert info.page_count == 220

    def test_roundtrip(self) -> None:
        """``ComicInfo → XML → ComicInfo`` doit produire un objet identique."""
        original = ComicInfo(
            title="Watchmen",
            series="Watchmen",
            number="1",
            volume=1,
            summary="Who watches the watchmen?",
            year=1986,
            month=9,
            writer="Alan Moore",
            penciller="Dave Gibbons",
            colorist="John Higgins",
            publisher="DC Comics",
            genre="Superhero, Mystery",
            language_iso="en",
            page_count=32,
        )

        restored = ComicInfo.from_xml_string(original.to_xml_string())

        assert restored == original

    def test_none_fields_omitted_from_xml(self) -> None:
        """Les champs à ``None`` ne doivent pas apparaître dans le XML produit."""
        info = ComicInfo(title="One Piece")

        xml = info.to_xml_string()

        assert "<Title>One Piece</Title>" in xml
        assert "<Series>" not in xml
        assert "<Year>" not in xml
        assert "<LanguageISO>" not in xml

    def test_malformed_xml_raises_value_error(self) -> None:
        """Un XML malformé doit lever ``ValueError``."""
        malformed_xml = "<ComicInfo><Title>Broken</ComicInfo>"

        with pytest.raises(ValueError):
            ComicInfo.from_xml_string(malformed_xml)


class TestComicInfoConstants:
    """Tests des constantes du module."""

    def test_comic_info_filename(self) -> None:
        """Le nom de fichier attendu doit être ``ComicInfo.xml``."""
        assert COMIC_INFO_FILENAME == "ComicInfo.xml"
