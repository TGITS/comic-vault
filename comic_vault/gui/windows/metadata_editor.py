"""
Éditeur de métadonnées ComicInfo.

Formulaire DearPyGui permettant de visualiser et modifier les
métadonnées d'une archive ouverte. Les modifications sont sauvegardées
dans ``ComicInfo.xml`` via ``CbzWriter.update_metadata()``.
"""

from __future__ import annotations

from comic_vault.gui.app import AppState


class MetadataEditor:
    """Fenêtre d'édition des métadonnées ComicInfo.

    Args:
        state: État global de l'application.
    """

    TAG = "metadata_editor"

    def __init__(self, state: AppState) -> None:
        self._state = state

    def build(self) -> None:
        """Crée le formulaire DearPyGui d'édition des métadonnées.

        Pré-remplit les champs depuis ``state.current_metadata`` si disponible.
        """
        raise NotImplementedError  # TODO — Sprint 5

    def populate(self) -> None:
        """Remplit les champs du formulaire avec les métadonnées courantes."""
        raise NotImplementedError  # TODO — Sprint 5

    def _on_save(self) -> None:
        """Callback : sauvegarde les métadonnées dans l'archive."""
        raise NotImplementedError  # TODO — Sprint 5

    def _on_cancel(self) -> None:
        """Callback : annule les modifications et ferme l'éditeur."""
        raise NotImplementedError  # TODO — Sprint 5
