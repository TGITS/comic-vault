"""Widget logique de grille de miniatures basé sur le cache local."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

from comic_vault.core.cache import ThumbnailCache, ThumbnailCacheStats
from comic_vault.core.image_ops import generate_thumbnail


@dataclass(frozen=True)
class ThumbnailGridStats:
    """Mesures de performance exposées par la grille de miniatures."""

    cache_stats: ThumbnailCacheStats
    generation_count: int
    total_generation_time_ms: float

    @property
    def average_generation_time_ms(self) -> float:
        """Retourne le temps moyen de génération, ou 0.0 si aucune génération."""
        if self.generation_count == 0:
            return 0.0
        return self.total_generation_time_ms / self.generation_count

    @property
    def hit_ratio(self) -> float:
        """Expose le ratio de hit du cache sous-jacent."""
        return self.cache_stats.hit_ratio


class ThumbnailGrid:
    """Produit et met en cache les miniatures utilisées par la vue bibliothèque."""

    def __init__(
        self,
        cache: ThumbnailCache,
        thumbnail_size: tuple[int, int] = (180, 260),
        thumbnail_generator: Callable[[bytes, tuple[int, int]], bytes] = generate_thumbnail,
    ) -> None:
        self._cache = cache
        self._thumbnail_size = thumbnail_size
        self._thumbnail_generator = thumbnail_generator
        self._generation_count = 0
        self._total_generation_time_ms = 0.0

    def get_or_create(self, source_path: Path, image_bytes: bytes) -> bytes:
        """Retourne une miniature cachee ou la génère si absente/invalide."""
        cached = self._cache.get(source_path)
        if cached is not None:
            return cached

        start_time = perf_counter()
        thumbnail = self._thumbnail_generator(image_bytes, self._thumbnail_size)
        elapsed_ms = (perf_counter() - start_time) * 1000.0

        self._generation_count += 1
        self._total_generation_time_ms += elapsed_ms
        self._cache.store(source_path, thumbnail)
        return thumbnail

    def stats(self) -> ThumbnailCacheStats:
        """Expose les statistiques d'utilisation du cache sous-jacent."""
        return self._cache.stats()

    def performance_stats(self) -> ThumbnailGridStats:
        """Expose les métriques de perf de génération + cache."""
        return ThumbnailGridStats(
            cache_stats=self._cache.stats(),
            generation_count=self._generation_count,
            total_generation_time_ms=self._total_generation_time_ms,
        )
