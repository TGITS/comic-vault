"""Modele de dialogue d'erreur orientee utilisateur.

Ce module centralise la classification des exceptions techniques vers un format
UI actionnable (categorie, message lisible, action recommandee).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from comic_vault.core.archive import ArchiveError, DependencyError, UnsupportedFormatError


class ErrorCategory(Enum):
    """Categories d'erreurs exposees a l'interface utilisateur."""

    DEPENDENCY_MISSING = "dependency_missing"
    UNSUPPORTED_FORMAT = "unsupported_format"
    INVALID_ARCHIVE = "invalid_archive"
    FILE_CONFLICT = "file_conflict"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class ErrorInfo:
    """Representation UI d'une erreur.

    Attributes:
        category: Categorie fonctionnelle de l'erreur.
        user_message: Message lisible pour l'utilisateur final.
        suggested_action: Action concrete recommandee.
        technical_details: Texte technique court (diagnostic).
    """

    category: ErrorCategory
    user_message: str
    suggested_action: str
    technical_details: str


def classify_error(exc: BaseException) -> ErrorInfo:
    """Convertit une exception en message actionnable pour l'UI."""
    technical_details = str(exc)

    if isinstance(exc, DependencyError):
        return ErrorInfo(
            category=ErrorCategory.DEPENDENCY_MISSING,
            user_message="Une dependance systeme requise est absente.",
            suggested_action="Installer la dependance manquante puis relancer l'action.",
            technical_details=technical_details,
        )

    if isinstance(exc, UnsupportedFormatError):
        return ErrorInfo(
            category=ErrorCategory.UNSUPPORTED_FORMAT,
            user_message="Le format de fichier n'est pas supporte.",
            suggested_action="Choisir une archive CBZ, CBR ou CB7 compatible.",
            technical_details=technical_details,
        )

    if isinstance(exc, ArchiveError):
        return ErrorInfo(
            category=ErrorCategory.INVALID_ARCHIVE,
            user_message="L'archive semble invalide ou corrompue.",
            suggested_action="Verifier le fichier source ou essayer une autre archive.",
            technical_details=technical_details,
        )

    if isinstance(exc, FileExistsError):
        return ErrorInfo(
            category=ErrorCategory.FILE_CONFLICT,
            user_message="Le fichier de destination existe deja.",
            suggested_action="Choisir un autre nom de fichier ou supprimer l'existant.",
            technical_details=technical_details,
        )

    return ErrorInfo(
        category=ErrorCategory.UNKNOWN,
        user_message="Une erreur inattendue est survenue.",
        suggested_action="Reessayer l'operation ou consulter les details techniques.",
        technical_details=technical_details,
    )
