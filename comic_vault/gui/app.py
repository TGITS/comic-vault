"""
Point d'entrée de l'application graphique Comic Vault.

Ce module initialise DearPyGui, crée l'état global de l'application
(``AppState``) et démarre la boucle d'événements principale.

La séparation entre ``AppState`` (données) et les fenêtres (affichage)
permet de tester la logique d'état sans démarrer la GUI.

Utilisation depuis ``main.py``::

    from comic_vault.gui.app import run
    run()
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from comic_vault.core.archive import Archive
from comic_vault.core.metadata import ComicInfo


@dataclass
class AppState:
    """État global de l'application partagé entre toutes les fenêtres.

    Cet objet est passé par référence aux fenêtres et widgets qui
    en ont besoin. Il constitue la source de vérité unique pour
    l'état courant de l'application.

    Attributes:
        current_archive: Archive actuellement ouverte, ou ``None``.
        current_page_index: Index de la page affichée (0-based).
        current_metadata: Métadonnées de l'archive courante, ou ``None``.
    """

    current_archive: Archive | None = field(default=None)
    current_page_index: int = field(default=0)
    current_metadata: ComicInfo | None = field(default=None)

    def reset(self) -> None:
        """Réinitialise l'état (fermeture d'une archive)."""
        self.current_archive = None
        self.current_page_index = 0
        self.current_metadata = None

    def open_archive(self, path: Path) -> None:
        """Ouvre une archive et met à jour l'état global.

        Args:
            path: Chemin vers le fichier archive.

        Raises:
            ArchiveError: Si le fichier ne peut pas être ouvert.
            UnsupportedFormatError: Si le format n'est pas reconnu.
        """
        raise NotImplementedError  # TODO — Sprint 4


def run() -> None:
    """Initialise DearPyGui et démarre la boucle d'événements principale.

    C'est le point d'entrée unique de l'interface graphique,
    appelé depuis ``main.py``.
    """
    raise NotImplementedError  # TODO — Sprint 4
