"""
Fenêtre principale de l'application Comic Vault.

Gère le layout global de l'interface : barre de menu, disposition
des panneaux principaux et coordination des autres fenêtres.

La fenêtre principale est créée en premier et reste ouverte pendant
toute la durée d'exécution de l'application.
"""

from __future__ import annotations

from comic_vault.gui.app import AppState


class MainWindow:
    """Fenêtre principale de l'application.

    Args:
        state: État global de l'application.
    """

    # Tag DearPyGui utilisé pour identifier la fenêtre principale
    TAG = "main_window"

    def __init__(self, state: AppState) -> None:
        self._state = state

    def build(self) -> None:
        """Crée et enregistre tous les éléments DearPyGui de la fenêtre.

        Doit être appelé une seule fois, après ``dpg.create_context()``.
        """
        raise NotImplementedError  # TODO — Sprint 4

    def _on_open_file(self) -> None:
        """Callback : l'utilisateur clique sur Fichier → Ouvrir."""
        raise NotImplementedError  # TODO — Sprint 4

    def _on_close(self) -> None:
        """Callback : fermeture de l'archive courante."""
        raise NotImplementedError  # TODO — Sprint 4

    def _on_about(self) -> None:
        """Callback : affiche la fenêtre À propos."""
        raise NotImplementedError  # TODO — Sprint 4
