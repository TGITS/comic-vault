"""Gestion d'une bibliothèque locale indexée en SQLite.

Ce module fournit les briques core du Sprint 6:
- scan de répertoires d'archives supportées
- persistance locale dans SQLite
- orchestration scan + index
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

_SUPPORTED_EXTENSIONS = {".cbz", ".cb7", ".cbr"}


@dataclass(frozen=True)
class LibraryEntry:
    """Représente une archive indexée dans la bibliothèque locale."""

    archive_path: Path
    archive_type: str
    file_name: str
    file_size: int
    title: str | None
    series: str | None
    indexed_at: str


@dataclass(frozen=True)
class LibraryScanSummary:
    """Résume le résultat d'un scan + index de bibliothèque."""

    scanned_files: int
    indexed_files: int


class LibraryScanner:
    """Scanne un répertoire pour détecter les archives supportées."""

    def scan_directory(self, root: Path) -> list[LibraryEntry]:
        """Retourne les archives supportées détectées sous ``root``.

        Args:
            root: Répertoire de départ du scan.

        Raises:
            FileNotFoundError: Si ``root`` n'existe pas ou n'est pas un répertoire.
        """
        if not root.exists() or not root.is_dir():
            raise FileNotFoundError(f"Répertoire introuvable: {root}")

        indexed_at = datetime.now(tz=UTC).isoformat(timespec="seconds")
        archive_files = sorted(
            [
                path
                for path in root.rglob("*")
                if path.is_file() and path.suffix.lower() in _SUPPORTED_EXTENSIONS
            ],
            key=lambda path: (path.name.lower(), str(path).lower()),
        )

        return [
            LibraryEntry(
                archive_path=path,
                archive_type=path.suffix.lower().removeprefix("."),
                file_name=path.name,
                file_size=path.stat().st_size,
                title=None,
                series=None,
                indexed_at=indexed_at,
            )
            for path in archive_files
        ]


class LibraryRepository:
    """Persistance SQLite des entrées de bibliothèque locale."""

    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path
        self._database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_schema()

    def _connect(self) -> sqlite3.Connection:
        """Crée une connexion SQLite locale."""
        connection = sqlite3.connect(self._database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize_schema(self) -> None:
        """Crée le schéma SQLite minimal si absent."""
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS library_entries (
                    archive_path TEXT PRIMARY KEY,
                    archive_type TEXT NOT NULL,
                    file_name TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    title TEXT NULL,
                    series TEXT NULL,
                    indexed_at TEXT NOT NULL
                )
                """
            )

    def upsert_entries(self, entries: list[LibraryEntry]) -> None:
        """Insère ou met à jour des entrées dans l'index local."""
        if not entries:
            return

        records = [
            (
                str(entry.archive_path),
                entry.archive_type,
                entry.file_name,
                entry.file_size,
                entry.title,
                entry.series,
                entry.indexed_at,
            )
            for entry in entries
        ]

        with self._connect() as connection:
            connection.executemany(
                """
                INSERT INTO library_entries (
                    archive_path,
                    archive_type,
                    file_name,
                    file_size,
                    title,
                    series,
                    indexed_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(archive_path) DO UPDATE SET
                    archive_type = excluded.archive_type,
                    file_name = excluded.file_name,
                    file_size = excluded.file_size,
                    title = excluded.title,
                    series = excluded.series,
                    indexed_at = excluded.indexed_at
                """,
                records,
            )

    def list_entries(self) -> list[LibraryEntry]:
        """Retourne les entrées indexées dans un ordre stable."""
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT archive_path, archive_type, file_name, file_size, title, series, indexed_at
                FROM library_entries
                ORDER BY file_name COLLATE NOCASE ASC, archive_path ASC
                """
            ).fetchall()

        return [
            LibraryEntry(
                archive_path=Path(row["archive_path"]),
                archive_type=str(row["archive_type"]),
                file_name=str(row["file_name"]),
                file_size=int(row["file_size"]),
                title=row["title"] if row["title"] is None else str(row["title"]),
                series=row["series"] if row["series"] is None else str(row["series"]),
                indexed_at=str(row["indexed_at"]),
            )
            for row in rows
        ]


class LibraryService:
    """Orchestre les opérations de scan et d'index de bibliothèque."""

    def __init__(self, scanner: LibraryScanner, repository: LibraryRepository) -> None:
        self._scanner = scanner
        self._repository = repository

    def scan_and_index(self, root: Path) -> LibraryScanSummary:
        """Scanne un répertoire puis persiste le résultat dans SQLite."""
        entries = self._scanner.scan_directory(root)
        self._repository.upsert_entries(entries)
        return LibraryScanSummary(scanned_files=len(entries), indexed_files=len(entries))

    def list_library(self) -> list[LibraryEntry]:
        """Retourne l'état courant de la bibliothèque indexée."""
        return self._repository.list_entries()
