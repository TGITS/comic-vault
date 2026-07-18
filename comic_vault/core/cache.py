"""Cache de miniatures avec invalidation par mtime et eviction LRU."""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path


@dataclass(frozen=True)
class ThumbnailCacheStats:
    """Statistiques d'utilisation du cache de miniatures."""

    hits: int = 0
    misses: int = 0
    invalidations: int = 0
    evictions: int = 0

    @property
    def hit_ratio(self) -> float:
        """Retourne le ratio de hit du cache dans [0.0, 1.0]."""
        total = self.hits + self.misses
        if total == 0:
            return 0.0
        return self.hits / total


@dataclass
class _CacheEntry:
    """Entrée interne du cache de miniatures."""

    source_path: Path
    source_mtime_ns: int
    thumbnail_path: Path


class ThumbnailCache:
    """Cache local de miniatures indexé par chemin source."""

    def __init__(self, cache_dir: Path, max_items: int = 256) -> None:
        if max_items < 1:
            raise ValueError("max_items doit être >= 1")

        self._cache_dir = cache_dir
        self._cache_dir.mkdir(parents=True, exist_ok=True)
        self._max_items = max_items
        self._entries: OrderedDict[str, _CacheEntry] = OrderedDict()

        self._hits = 0
        self._misses = 0
        self._invalidations = 0
        self._evictions = 0

    @staticmethod
    def _entry_key(source_path: Path) -> str:
        """Construit une clé stable pour un chemin source."""
        normalized = str(source_path.resolve()).lower()
        return sha256(normalized.encode("utf-8")).hexdigest()

    def _thumbnail_path_for(self, source_path: Path) -> Path:
        """Retourne le chemin de fichier cache associé à une source."""
        return self._cache_dir / f"{self._entry_key(source_path)}.jpg"

    def _evict_if_needed(self) -> None:
        """Applique la politique d'éviction LRU selon la capacité."""
        while len(self._entries) > self._max_items:
            _, entry = self._entries.popitem(last=False)
            if entry.thumbnail_path.exists():
                entry.thumbnail_path.unlink()
            self._evictions += 1

    def store(self, source_path: Path, thumbnail_bytes: bytes) -> None:
        """Stocke/actualise une miniature pour un fichier source."""
        source_mtime_ns = source_path.stat().st_mtime_ns
        thumbnail_path = self._thumbnail_path_for(source_path)
        thumbnail_path.write_bytes(thumbnail_bytes)

        key = self._entry_key(source_path)
        self._entries[key] = _CacheEntry(
            source_path=source_path,
            source_mtime_ns=source_mtime_ns,
            thumbnail_path=thumbnail_path,
        )
        self._entries.move_to_end(key)
        self._evict_if_needed()

    def get(self, source_path: Path) -> bytes | None:
        """Retourne la miniature en cache si valide, sinon ``None``."""
        key = self._entry_key(source_path)
        entry = self._entries.get(key)
        if entry is None:
            self._misses += 1
            return None

        current_mtime_ns = source_path.stat().st_mtime_ns
        if current_mtime_ns != entry.source_mtime_ns:
            self._invalidations += 1
            self._misses += 1
            if entry.thumbnail_path.exists():
                entry.thumbnail_path.unlink()
            del self._entries[key]
            return None

        if not entry.thumbnail_path.exists():
            self._misses += 1
            del self._entries[key]
            return None

        payload = entry.thumbnail_path.read_bytes()
        self._hits += 1
        self._entries.move_to_end(key)
        return payload

    def stats(self) -> ThumbnailCacheStats:
        """Retourne un snapshot des statistiques du cache."""
        return ThumbnailCacheStats(
            hits=self._hits,
            misses=self._misses,
            invalidations=self._invalidations,
            evictions=self._evictions,
        )
