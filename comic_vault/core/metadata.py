"""
Modèle de données pour les métadonnées ComicInfo.xml.

Le format ``ComicInfo.xml`` est un standard de facto initialement défini
par le lecteur ComicRack, maintenu aujourd'hui par la communauté Anansi.
Il est supporté par la grande majorité des lecteurs de comics numériques.

Référence du schéma v2.1 :
    https://anansi-project.github.io/docs/comicinfo/schemas/v2.1

Exemple d'utilisation::

    info = ComicInfo(
        title="Le Monde sans fin",
        series="Le Monde sans fin",
        number="1",
        writer="Jean-Marc Rochette",
        year=2021,
        language_iso="fr",
    )
    xml_str = info.to_xml_string()

    # Lecture depuis une chaîne XML
    info2 = ComicInfo.from_xml_string(xml_str)
    assert info2.title == "Le Monde sans fin"
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import ClassVar

# Nom du fichier de métadonnées attendu à la racine d'une archive
COMIC_INFO_FILENAME = "ComicInfo.xml"


@dataclass
class ComicInfo:
    """Représentation des métadonnées d'un comic au format ComicInfo v2.1.

    Tous les champs sont optionnels. Un comic peut n'avoir aucune métadonnée.
    Les auteurs multiples sont séparés par des virgules dans un même champ
    (ex : ``writer = "Alan Moore, Grant Morrison"``).

    Attributes:
        title: Titre du numéro (ex : "Le Retour du Chevalier Noir").
        series: Nom de la série (ex : "Batman").
        number: Numéro dans la série, en chaîne car peut être "HS" ou "0.5".
        volume: Numéro de volume / tome.
        summary: Résumé ou synopsis du numéro.
        year: Année de publication originale.
        month: Mois de publication (1–12).
        writer: Scénariste(s), séparés par des virgules.
        penciller: Dessinateur(s) au crayon.
        inker: Encreur(s).
        colorist: Coloriste(s).
        letterer: Lettreur(s).
        publisher: Éditeur (ex : "DC Comics", "Dargaud").
        genre: Genre(s) séparés par des virgules (ex : "Super-héros, Action").
        language_iso: Code langue ISO 639-1 (ex : "fr", "en", "ja").
        page_count: Nombre total de pages.
    """

    title: str | None = field(default=None)
    series: str | None = field(default=None)
    number: str | None = field(default=None)
    volume: int | None = field(default=None)
    summary: str | None = field(default=None)
    year: int | None = field(default=None)
    month: int | None = field(default=None)
    writer: str | None = field(default=None)
    penciller: str | None = field(default=None)
    inker: str | None = field(default=None)
    colorist: str | None = field(default=None)
    letterer: str | None = field(default=None)
    publisher: str | None = field(default=None)
    genre: str | None = field(default=None)
    language_iso: str | None = field(default=None)
    page_count: int | None = field(default=None)

    # Correspondances champ Python ↔ tag XML ComicInfo
    _XML_FIELD_MAP: ClassVar[dict[str, str]] = {
        "title": "Title",
        "series": "Series",
        "number": "Number",
        "volume": "Volume",
        "summary": "Summary",
        "year": "Year",
        "month": "Month",
        "writer": "Writer",
        "penciller": "Penciller",
        "inker": "Inker",
        "colorist": "Colorist",
        "letterer": "Letterer",
        "publisher": "Publisher",
        "genre": "Genre",
        "language_iso": "LanguageISO",
        "page_count": "PageCount",
    }

    # Champs dont la valeur XML est un entier
    _INT_FIELDS: ClassVar[frozenset[str]] = frozenset(
        {"volume", "year", "month", "page_count"}
    )

    @classmethod
    def from_xml_string(cls, xml_content: str) -> ComicInfo:
        """Construit un ``ComicInfo`` depuis une chaîne XML ComicInfo.xml.

        Les champs absents du XML restent à ``None``.
        Un XML malformé lève ``ValueError`` plutôt que de retourner
        silencieusement un objet incomplet.

        Args:
            xml_content: Contenu brut du fichier ComicInfo.xml.

        Returns:
            Instance ``ComicInfo`` peuplée avec les données du XML.

        Raises:
            ValueError: Si le XML est malformé ou ne correspond pas
                au schéma ComicInfo.
        """
        try:
            root = ET.fromstring(xml_content)
        except ET.ParseError as exc:
            raise ValueError("ComicInfo XML malformé") from exc

        if root.tag != "ComicInfo":
            raise ValueError("Racine XML invalide : attendu 'ComicInfo'")

        field_map = cls._XML_FIELD_MAP
        int_fields = cls._INT_FIELDS
        info = cls()

        for python_field, xml_tag in field_map.items():
            node = root.find(xml_tag)
            if node is None or node.text is None:
                continue

            raw_value = node.text.strip()
            if raw_value == "":
                continue

            if python_field in int_fields:
                try:
                    setattr(info, python_field, int(raw_value))
                except ValueError as exc:
                    raise ValueError(
                        f"Valeur entière invalide pour '{xml_tag}': '{raw_value}'"
                    ) from exc
            else:
                setattr(info, python_field, raw_value)

        return info

    @classmethod
    def from_xml_file(cls, path: Path) -> ComicInfo:
        """Lit un fichier ``ComicInfo.xml`` et retourne un ``ComicInfo``.

        Args:
            path: Chemin vers le fichier ComicInfo.xml.

        Returns:
            Instance ``ComicInfo`` peuplée avec les données du fichier.

        Raises:
            FileNotFoundError: Si le fichier n'existe pas.
            ValueError: Si le XML est malformé.
        """
        return cls.from_xml_string(path.read_text(encoding="utf-8"))

    def to_xml_string(self) -> str:
        """Sérialise les métadonnées en XML ComicInfo.xml valide.

        Les champs à ``None`` ne sont pas inclus dans le XML produit.

        Returns:
            Chaîne XML encodée en UTF-8, déclarée avec la balise
            ``<?xml version='1.0' encoding='utf-8'?>``.
        """
        root = ET.Element("ComicInfo")

        for python_field, xml_tag in self._XML_FIELD_MAP.items():
            value = getattr(self, python_field)
            if value is None:
                continue

            child = ET.SubElement(root, xml_tag)
            child.text = str(value)

        xml_bytes: bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
        return xml_bytes.decode("utf-8")

    def to_xml_file(self, path: Path) -> None:
        """Écrit les métadonnées dans un fichier ComicInfo.xml.

        Args:
            path: Chemin de destination du fichier.
        """
        path.write_text(self.to_xml_string(), encoding="utf-8")
