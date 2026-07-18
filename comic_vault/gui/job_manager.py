"""Adaptateur GUI pour piloter la file de jobs applicative."""

from __future__ import annotations

from collections.abc import Callable

from comic_vault.core.job_queue import JobQueue, JobSnapshot


class JobManager:
    """Facade GUI autour de `JobQueue`."""

    def __init__(self, queue: JobQueue | None = None) -> None:
        self._queue = queue or JobQueue()

    def submit(
        self,
        name: str,
        task: Callable[[Callable[[int], None]], object],
    ) -> str:
        """Soumet un job a la file et retourne son identifiant."""
        return self._queue.enqueue(name, task)

    def run_next(self) -> JobSnapshot | None:
        """Execute le prochain job de la file."""
        return self._queue.run_next()

    def cancel(self, job_id: str) -> None:
        """Annule un job en attente."""
        self._queue.cancel(job_id)

    def get(self, job_id: str) -> JobSnapshot:
        """Retourne un snapshot d'un job."""
        return self._queue.get_job(job_id)

    def list_all(self) -> list[JobSnapshot]:
        """Retourne tous les jobs connus de la file."""
        return self._queue.list_jobs()
