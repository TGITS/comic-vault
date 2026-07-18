"""
Widget de navigation entre les pages d'un comic.

Fournit les contrôles page précédente / page suivante / aller à la page N,
ainsi qu'un indicateur textuel ``Page X / N``.

Ce widget ne connaît pas l'archive directement ; il communique
via des callbacks pour rester découplé.

Exemple::

    nav = PageNavigator(
        parent="reader_panel",
        on_page_change=lambda idx: reader.show_page(idx),
        total_pages=42,
    )
    nav.build()
    nav.set_current(0)
"""

from __future__ import annotations

from collections.abc import Callable


class PageNavigator:
    """Contrôles de navigation entre les pages d'un comic.

    Args:
        parent: Tag DearPyGui du conteneur parent.
        on_page_change: Callback appelé avec le nouvel index de page
            quand l'utilisateur navigue.
        total_pages: Nombre total de pages.
        tag: Tag unique pour ce widget (auto-généré si absent).
    """

    def __init__(
        self,
        parent: str | int,
        on_page_change: Callable[[int], None],
        total_pages: int = 0,
        tag: str | None = None,
    ) -> None:
        self._parent = parent
        self._on_page_change = on_page_change
        self._total_pages = total_pages
        self._current_index = 0
        self._tag = tag or f"page_navigator_{id(self)}"

    def build(self) -> None:
        """Crée les éléments DearPyGui du navigateur dans le parent."""
        return None

    def set_current(self, index: int) -> None:
        """Met à jour l'indicateur de page courante.

        Args:
            index: Index 0-based de la page courante.
        """
        if self._total_pages <= 0:
            self._current_index = 0
            return

        self._current_index = max(0, min(index, self._total_pages - 1))

    def set_total(self, total: int) -> None:
        """Met à jour le nombre total de pages.

        Args:
            total: Nombre total de pages de l'archive.
        """
        self._total_pages = max(0, total)
        if self._total_pages == 0:
            self._current_index = 0
            return
        self._current_index = min(self._current_index, self._total_pages - 1)

    def _on_prev(self) -> None:
        """Callback : bouton page précédente."""
        if self._total_pages <= 0:
            return

        new_index = max(0, self._current_index - 1)
        if new_index != self._current_index:
            self._current_index = new_index
            self._on_page_change(new_index)

    def _on_next(self) -> None:
        """Callback : bouton page suivante."""
        if self._total_pages <= 0:
            return

        new_index = min(self._total_pages - 1, self._current_index + 1)
        if new_index != self._current_index:
            self._current_index = new_index
            self._on_page_change(new_index)

    def _on_goto(self, sender: object, value: int) -> None:
        """Callback : saisie directe du numéro de page.

        Args:
            sender: Tag de l'élément DearPyGui émetteur.
            value: Numéro de page saisi (1-based depuis l'interface).
        """
        _ = sender
        if self._total_pages <= 0:
            return

        zero_based = max(0, min(value - 1, self._total_pages - 1))
        self._current_index = zero_based
        self._on_page_change(zero_based)
