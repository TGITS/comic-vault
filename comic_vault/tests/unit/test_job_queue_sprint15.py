"""Tests RED Sprint 15 pour la queue de jobs en arriere-plan."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from comic_vault.core.job_queue import JobQueue, JobStatus
from comic_vault.gui.app import AppState


def _tick(progress: Callable[[int], None]) -> str:
    progress(10)
    progress(50)
    progress(100)
    return "ok"


class TestJobQueue:
    """Specifie le comportement attendu de la file de jobs."""

    def test_enqueue_creates_pending_job(self) -> None:
        queue = JobQueue()

        job_id = queue.enqueue("scan", _tick)
        snapshot = queue.get_job(job_id)

        assert snapshot.id == job_id
        assert snapshot.name == "scan"
        assert snapshot.status is JobStatus.PENDING
        assert snapshot.progress == 0
        assert snapshot.error is None

    def test_run_next_updates_progress_and_marks_done(self) -> None:
        queue = JobQueue()
        job_id = queue.enqueue("convert", _tick)

        queue.run_next()
        snapshot = queue.get_job(job_id)

        assert snapshot.status is JobStatus.DONE
        assert snapshot.progress == 100
        assert snapshot.result == "ok"

    def test_cancel_pending_job_prevents_execution(self) -> None:
        was_called = False

        def task(progress: Callable[[int], None]) -> str:
            nonlocal was_called
            was_called = True
            progress(100)
            return "never"

        queue = JobQueue()
        job_id = queue.enqueue("enrich", task)

        queue.cancel(job_id)
        queue.run_next()
        snapshot = queue.get_job(job_id)

        assert snapshot.status is JobStatus.CANCELLED
        assert snapshot.progress == 0
        assert was_called is False

    def test_failing_job_is_marked_error(self) -> None:
        def failing(progress: Callable[[int], None]) -> str:
            progress(15)
            raise RuntimeError("boom")

        queue = JobQueue()
        job_id = queue.enqueue("scan", failing)

        queue.run_next()
        snapshot = queue.get_job(job_id)

        assert snapshot.status is JobStatus.ERROR
        assert snapshot.progress == 15
        assert snapshot.error is not None
        assert "boom" in snapshot.error


class TestAppStateJobBranching:
    """Specifie le branchement des jobs scan/convert/enrich via AppState."""

    def test_schedule_library_scan_job_updates_state_when_run(self, tmp_path: Path) -> None:
        source = tmp_path / "library"
        source.mkdir()
        (source / "issue.cbz").write_bytes(b"cbz")
        database = tmp_path / "library.db"

        state = AppState()
        job_id = state.schedule_library_scan_job(source, database)

        pending = state.get_job(job_id)
        assert pending.status is JobStatus.PENDING

        done = state.run_next_job()
        assert done is not None
        assert done.status is JobStatus.DONE
        assert [entry.file_name for entry in state.list_library_entries()] == ["issue.cbz"]

    def test_schedule_conversion_and_enrichment_jobs_delegate_to_queue(self) -> None:
        state = AppState()

        conversion_id = state.schedule_conversion_job("convert", lambda progress: "converted")
        enrichment_id = state.schedule_enrichment_job("enrich", lambda progress: "enriched")

        first = state.run_next_job()
        second = state.run_next_job()

        assert first is not None
        assert second is not None
        assert {first.id, second.id} == {conversion_id, enrichment_id}
        assert {first.result, second.result} == {"converted", "enriched"}
