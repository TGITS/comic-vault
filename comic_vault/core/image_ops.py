"""
Opérations sur les images via Pillow.

Ce module expose des fonctions pures de transformation d'images.
Chaque fonction reçoit des ``bytes`` (contenu brut d'une image) et
retourne des ``bytes``. Cela les rend utilisables avec n'importe quelle
source (archive, fichier, réseau) et facilite les tests.

Aucune dépendance vers les modules ``gui/`` ou ``core/archive.py``
n'est autorisée ici.

Exemple d'utilisation::

    from comic_vault.core.image_ops import convert_format, generate_thumbnail

    with open("page.png", "rb") as f:
        raw = f.read()

    jpeg_bytes = convert_format(raw, target_format="JPEG", quality=85)
    thumb_bytes = generate_thumbnail(raw, size=(200, 300))
"""

from __future__ import annotations

# Formats d'image supportés en sortie des opérations de conversion
SUPPORTED_OUTPUT_FORMATS = frozenset({"JPEG", "PNG", "WEBP"})


class ImageOpsError(Exception):
    """Erreur lors d'une opération de traitement d'image."""


def convert_format(
    image_bytes: bytes,
    target_format: str,
    quality: int = 85,
) -> bytes:
    """Convertit une image vers le format cible.

    Args:
        image_bytes: Contenu brut de l'image source (tout format Pillow).
        target_format: Format de sortie : ``"JPEG"``, ``"PNG"`` ou ``"WEBP"``.
        quality: Niveau de qualité pour les formats avec pertes (1–100).
            Sans effet pour PNG.

    Returns:
        Contenu de l'image convertie en bytes.

    Raises:
        ImageOpsError: Si ``target_format`` n'est pas supporté ou si
            l'image ne peut pas être décodée.
        ValueError: Si ``quality`` n'est pas dans l'intervalle [1, 100].

    Example::

        jpeg_bytes = convert_format(png_bytes, "JPEG", quality=90)
    """
    raise NotImplementedError  # TODO — Sprint 2


def resize(
    image_bytes: bytes,
    max_width: int,
    max_height: int,
    keep_aspect_ratio: bool = True,
) -> bytes:
    """Redimensionne une image dans les dimensions maximales spécifiées.

    Si ``keep_aspect_ratio`` est ``True``, l'image est redimensionnée
    proportionnellement pour tenir dans la boîte ``max_width × max_height``
    sans déformation.

    Args:
        image_bytes: Contenu brut de l'image source.
        max_width: Largeur maximale en pixels.
        max_height: Hauteur maximale en pixels.
        keep_aspect_ratio: Si ``True``, conserve les proportions d'origine.

    Returns:
        Contenu de l'image redimensionnée en bytes, dans le même format
        que l'image source.

    Raises:
        ImageOpsError: Si l'image ne peut pas être décodée.
        ValueError: Si ``max_width`` ou ``max_height`` est inférieur à 1.
    """
    raise NotImplementedError  # TODO — Sprint 2


def generate_thumbnail(
    image_bytes: bytes,
    size: tuple[int, int] = (200, 300),
) -> bytes:
    """Génère une miniature JPEG d'une image.

    La miniature conserve le ratio d'aspect et est encodée en JPEG
    avec une qualité fixe de 75 (optimisée pour l'affichage en liste).

    Args:
        image_bytes: Contenu brut de l'image source.
        size: Dimensions maximales de la miniature ``(largeur, hauteur)``.

    Returns:
        Miniature encodée en JPEG en bytes.

    Raises:
        ImageOpsError: Si l'image ne peut pas être décodée.
    """
    raise NotImplementedError  # TODO — Sprint 2


def get_image_info(image_bytes: bytes) -> dict[str, object]:
    """Retourne les informations d'une image sans la décoder complètement.

    Args:
        image_bytes: Contenu brut de l'image.

    Returns:
        Dictionnaire avec les clés :
        - ``"format"`` (str) : format Pillow (``"JPEG"``, ``"PNG"``, …)
        - ``"width"`` (int) : largeur en pixels
        - ``"height"`` (int) : hauteur en pixels
        - ``"mode"`` (str) : mode colorimétrique Pillow (``"RGB"``, ``"L"``, …)
        - ``"size_bytes"`` (int) : taille des données brutes

    Raises:
        ImageOpsError: Si l'image ne peut pas être décodée.
    """
    raise NotImplementedError  # TODO — Sprint 2


def batch_convert(
    images: list[bytes],
    target_format: str,
    quality: int = 85,
    progress_callback: object | None = None,
) -> list[bytes]:
    """Convertit une liste d'images vers le format cible.

    Applique ``convert_format`` à chaque élément de ``images``.
    Utile pour homogénéiser les images d'une archive entière.

    Args:
        images: Liste de contenus bruts des images à convertir.
        target_format: Format de sortie (``"JPEG"``, ``"PNG"``, ``"WEBP"``).
        quality: Niveau de qualité pour les formats avec pertes (1–100).
        progress_callback: Callable optionnel appelé après chaque image avec
            la signature ``callback(current: int, total: int) -> None``.
            Permet de mettre à jour une barre de progression depuis la GUI.

    Returns:
        Liste des images converties en bytes, dans le même ordre que ``images``.

    Raises:
        ImageOpsError: Si l'une des images ne peut pas être convertie.
    """
    raise NotImplementedError  # TODO — Sprint 2
