"""Tests RED Sprint 17 pour le watch mode de bibliothèque."""

from __future__ import annotations

from pathlib import Path

from comic_vault.core.watch_service import WatchEvent, WatchService


class TestWatchService:
    """Spécifie debounce, filtrage extensions et stabilité des notifications."""

    def test_filters_out_unsupported_extensions(self, tmp_path: Path) -> None:
        service = WatchService(debounce_seconds=0.25)
        service.process_fs_event(
            path=tmp_path / "notes.txt",
            event_type="created",
            occurred_at=10.0,
        )
        service.process_fs_event(
            path=tmp_path / "issue.cbz",
            event_type="created",
            occurred_at=10.0,
        )

        notifications = service.drain_notifications(now=10.5)

        assert notifications == [
            WatchEvent(path=tmp_path / "issue.cbz", event_type="created")
        ]

    def test_debounce_coalesces_rapid_duplicate_events(self, tmp_path: Path) -> None:
        service = WatchService(debounce_seconds=0.50)
        target = tmp_path / "issue.cbz"

        service.process_fs_event(path=target, event_type="modified", occurred_at=1.00)
        service.process_fs_event(path=target, event_type="modified", occurred_at=1.20)
        service.process_fs_event(path=target, event_type="modified", occurred_at=1.35)

        notifications = service.drain_notifications(now=1.90)

        assert notifications == [WatchEvent(path=target, event_type="modified")]

    def test_notification_order_is_stable(self, tmp_path: Path) -> None:
        service = WatchService(debounce_seconds=0.10)
        first = tmp_path / "first.cbz"
        second = tmp_path / "second.cb7"

        service.process_fs_event(path=second, event_type="created", occurred_at=5.30)
        service.process_fs_event(path=first, event_type="deleted", occurred_at=5.10)

        notifications = service.drain_notifications(now=5.60)

        assert notifications == [
            WatchEvent(path=first, event_type="deleted"),
            WatchEvent(path=second, event_type="created"),
        ]
