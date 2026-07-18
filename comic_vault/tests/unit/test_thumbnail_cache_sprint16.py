"""Tests RED Sprint 16 pour le cache de miniatures."""

from __future__ import annotations

import io
from pathlib import Path

from PIL import Image

from comic_vault.core.cache import ThumbnailCache, ThumbnailCacheStats
from comic_vault.gui.widgets.thumbnail_grid import ThumbnailGrid


def _write_file(path: Path, payload: bytes) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return path


def _make_png_bytes(width: int = 100, height: int = 150, color: str = "red") -> bytes:
    """Génère un PNG minimal en mémoire pour tests de miniatures."""
    buf = io.BytesIO()
    img = Image.new("RGB", (width, height), color)
    img.save(buf, format="PNG")
    return buf.getvalue()


class TestThumbnailCache:
    """Spécifie les invariants hit/miss, invalidation et éviction LRU."""

    def test_get_returns_miss_then_hit_after_store(self, tmp_path: Path) -> None:
        cache_dir = tmp_path / "thumb-cache"
        source = _write_file(tmp_path / "library" / "issue-1.cbz", b"cbz")
        cache = ThumbnailCache(cache_dir=cache_dir, max_items=4)

        assert cache.get(source) is None

        cache.store(source, b"thumb-1")

        assert cache.get(source) == b"thumb-1"

        stats = cache.stats()
        assert isinstance(stats, ThumbnailCacheStats)
        assert stats.hits == 1
        assert stats.misses == 1

    def test_get_invalidates_entry_when_source_mtime_changes(self, tmp_path: Path) -> None:
        source = _write_file(tmp_path / "library" / "issue-2.cbz", b"v1")
        cache = ThumbnailCache(cache_dir=tmp_path / "thumb-cache", max_items=4)
        cache.store(source, b"thumb-v1")

        first = cache.get(source)
        assert first == b"thumb-v1"

        source.write_bytes(b"v2")

        second = cache.get(source)
        assert second is None

        stats = cache.stats()
        assert stats.invalidations == 1

    def test_store_evicts_least_recently_used_when_capacity_reached(self, tmp_path: Path) -> None:
        cache = ThumbnailCache(cache_dir=tmp_path / "thumb-cache", max_items=2)
        source_a = _write_file(tmp_path / "library" / "a.cbz", b"a")
        source_b = _write_file(tmp_path / "library" / "b.cbz", b"b")
        source_c = _write_file(tmp_path / "library" / "c.cbz", b"c")

        cache.store(source_a, b"thumb-a")
        cache.store(source_b, b"thumb-b")

        assert cache.get(source_a) == b"thumb-a"

        cache.store(source_c, b"thumb-c")

        assert cache.get(source_b) is None
        assert cache.get(source_a) == b"thumb-a"
        assert cache.get(source_c) == b"thumb-c"

        stats = cache.stats()
        assert stats.evictions == 1

    def test_stats_exposes_hit_ratio(self, tmp_path: Path) -> None:
        cache = ThumbnailCache(cache_dir=tmp_path / "thumb-cache", max_items=2)
        source_a = _write_file(tmp_path / "library" / "a.cbz", b"a")

        cache.get(source_a)
        cache.store(source_a, b"thumb-a")
        cache.get(source_a)

        stats = cache.stats()
        assert stats.hits == 1
        assert stats.misses == 1
        assert stats.hit_ratio == 0.5


class TestThumbnailGridInstrumentation:
    """Valide les métriques de génération exposées par la grille."""

    def test_performance_stats_track_generation_and_cache_hits(self, tmp_path: Path) -> None:
        source = _write_file(tmp_path / "library" / "issue.cbz", b"cbz")
        cache = ThumbnailCache(cache_dir=tmp_path / "thumb-cache", max_items=2)
        payload = _make_png_bytes()

        def fake_generator(image_bytes: bytes, size: tuple[int, int]) -> bytes:
            _ = image_bytes, size
            return b"thumb-generated"

        grid = ThumbnailGrid(cache, thumbnail_generator=fake_generator)

        first = grid.get_or_create(source, payload)
        second = grid.get_or_create(source, payload)

        assert first == b"thumb-generated"
        assert second == b"thumb-generated"

        perf = grid.performance_stats()
        assert perf.generation_count == 1
        assert perf.total_generation_time_ms >= 0.0
        assert perf.average_generation_time_ms >= 0.0
        assert perf.hit_ratio == 0.5
