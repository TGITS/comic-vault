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

import io
from collections.abc import Callable

from PIL import Image, UnidentifiedImageError

# Formats d'image supportés en sortie des opérations de conversion
SUPPORTED_OUTPUT_FORMATS = frozenset({"JPEG", "PNG", "WEBP"})


class ImageOpsError(Exception):
    """Erreur lors d'une opération de traitement d'image."""


def _load_image(image_bytes: bytes) -> Image.Image:
    """Charge une image PIL depuis des bytes en levant une erreur métier."""
    try:
        image = Image.open(io.BytesIO(image_bytes))
        image.load()
        return image
    except (UnidentifiedImageError, OSError) as exc:
        raise ImageOpsError("Impossible de décoder l'image") from exc


def _save_image(image: Image.Image, fmt: str, quality: int = 85) -> bytes:
    """Encode une image PIL au format demandé et retourne les bytes."""
    output = io.BytesIO()
    save_kwargs: dict[str, object] = {}

    if fmt in {"JPEG", "WEBP"}:
        save_kwargs["quality"] = quality

    image.save(output, format=fmt, **save_kwargs)
    return output.getvalue()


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
    normalized_target = target_format.strip().upper()
    if normalized_target not in SUPPORTED_OUTPUT_FORMATS:
        raise ImageOpsError(f"Format de sortie non supporté: {target_format}")

    if quality < 1 or quality > 100:
        raise ValueError("quality doit être dans [1, 100]")

    image = _load_image(image_bytes)
    with image:
        if normalized_target == "JPEG" and image.mode not in {"RGB", "L"}:
            image = image.convert("RGB")

        return _save_image(image, normalized_target, quality=quality)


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
    if max_width < 1 or max_height < 1:
        raise ValueError("max_width et max_height doivent être >= 1")

    image = _load_image(image_bytes)
    with image:
        source_format = image.format or "PNG"
        if keep_aspect_ratio:
            resized = image.copy()
            resized.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
        else:
            target_width = min(max_width, image.width)
            target_height = min(max_height, image.height)
            resized = image.resize((target_width, target_height), Image.Resampling.LANCZOS)

        with resized:
            if source_format == "JPEG" and resized.mode not in {"RGB", "L"}:
                resized = resized.convert("RGB")

            quality = 85
            return _save_image(resized, source_format, quality=quality)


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
    image = _load_image(image_bytes)
    with image:
        thumbnail = image.copy()
        thumbnail.thumbnail(size, Image.Resampling.LANCZOS)

        with thumbnail:
            if thumbnail.mode not in {"RGB", "L"}:
                thumbnail = thumbnail.convert("RGB")
            return _save_image(thumbnail, "JPEG", quality=75)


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
    image = _load_image(image_bytes)
    with image:
        return {
            "format": image.format,
            "width": image.width,
            "height": image.height,
            "mode": image.mode,
            "size_bytes": len(image_bytes),
        }


def batch_convert(
    images: list[bytes],
    target_format: str,
    quality: int = 85,
    progress_callback: Callable[[int, int], None] | None = None,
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
    converted_images: list[bytes] = []
    total = len(images)

    for index, image_bytes in enumerate(images, start=1):
        converted_image = convert_format(
            image_bytes,
            target_format=target_format,
            quality=quality,
        )
        converted_images.append(converted_image)
        if progress_callback is not None:
            progress_callback(index, total)

    return converted_images
