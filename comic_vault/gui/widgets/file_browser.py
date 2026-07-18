"""
Widget de sélection de fichier ou répertoire.

Encapsule le dialogue natif de DearPyGui pour ouvrir un fichier
ou un répertoire, avec filtrage par extension.

Exemple d'utilisation::

    def on_file_selected(path: Path) -> None:
        state.open_archive(path)

    browser = FileBrowser(
        callback=on_file_selected,
        extensions=[".cbz", ".cbr", ".cb7"],
        label="Ouvrir un comic",
    )
    browser.show()
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path


class FileBrowser:
    """Dialogue de sélection de fichier intégrant DearPyGui file dialog.

    Args:
        callback: Fonction appelée avec le ``Path`` sélectionné.
        extensions: Liste des extensions acceptées (ex : ``[".cbz", ".cbr"]``).
            Si vide, tous les fichiers sont acceptés.
        label: Titre du dialogue.
    """

    def __init__(
        self,
        callback: Callable[[Path], None],
        extensions: list[str] | None = None,
        label: str = "Sélectionner un fichier",
    ) -> None:
        self._callback = callback
        self._extensions = extensions or []
        self._label = label
        self._dialog_tag: str | None = None

    def show(self) -> None:
        """Affiche le dialogue de sélection de fichier."""
        self._dialog_tag = f"file_dialog_{id(self)}"

    def _on_selected(self, sender: object, app_data: dict[str, object]) -> None:
        """Callback interne DearPyGui appelé à la sélection d'un fichier.

        Args:
            sender: Tag de l'élément DearPyGui émetteur.
            app_data: Données DearPyGui contenant les chemins sélectionnés.
        """
        _ = sender
        selected_paths = self.parse_drop_paths(app_data.get("file_path_name"))
        if not selected_paths:
            return

        self._callback(selected_paths[0])

    def parse_drop_paths(self, payload: object | None) -> list[Path]:
        """Normalise un payload de chemins droppés et filtre les extensions.

        Args:
            payload: Chemin unique ou collection de chemins.

        Returns:
            Liste de chemins valides et supportés.
        """
        if payload is None:
            return []

        candidates: list[object]
        if isinstance(payload, (str, Path)):
            candidates = [payload]
        elif isinstance(payload, list | tuple):
            candidates = list(payload)
        else:
            return []

        allowed_extensions = {ext.lower() for ext in self._extensions}
        normalized_paths: list[Path] = []
        for candidate in candidates:
            raw = str(candidate).strip()
            if raw == "":
                continue

            path = Path(raw)
            if allowed_extensions and path.suffix.lower() not in allowed_extensions:
                continue
            normalized_paths.append(path)

        return normalized_paths
