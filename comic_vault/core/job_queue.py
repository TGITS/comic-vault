"""File de jobs synchrones avec suivi d'etat et progression."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from typing import TypeVar
from uuid import uuid4

T = TypeVar("T")
ProgressCallback = Callable[[int], None]
JobTask = Callable[[ProgressCallback], object]


class JobStatus(Enum):
    """Etat d'execution d'un job dans la file."""

    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    ERROR = "error"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class JobSnapshot:
    """Vue immuable de l'etat d'un job."""

    id: str
    name: str
    status: JobStatus
    progress: int
    result: object | None = None
    error: str | None = None


@dataclass
class _JobRecord:
    """Etat mutable interne d'un job."""

    id: str
    name: str
    task: JobTask
    status: JobStatus = JobStatus.PENDING
    progress: int = 0
    result: object | None = None
    error: str | None = None


class _JobScheduler:
    """Gère l'ordre d'exécution des jobs."""

    def __init__(self) -> None:
        self._queue: deque[str] = deque()

    def schedule(self, job_id: str) -> None:
        """Planifie un identifiant de job pour exécution future."""
        self._queue.append(job_id)

    def pop_next(self) -> str | None:
        """Retourne le prochain job planifié, sinon None."""
        if not self._queue:
            return None
        return self._queue.popleft()


class _JobWorker:
    """Exécute un job unique et met à jour son état."""

    @staticmethod
    def _build_progress_callback(record: _JobRecord) -> ProgressCallback:
        """Construit un callback de progression lié à un job."""

        def on_progress(value: int) -> None:
            record.progress = max(0, min(100, value))

        return on_progress

    def run(self, record: _JobRecord) -> None:
        """Exécute le job fourni en mettant à jour son état."""
        record.status = JobStatus.RUNNING
        on_progress = self._build_progress_callback(record)

        try:
            record.result = record.task(on_progress)
        except Exception as exc:  # pragma: no cover - couvert via tests comportementaux
            record.status = JobStatus.ERROR
            record.error = str(exc)
        else:
            record.status = JobStatus.DONE
            if record.progress < 100:
                record.progress = 100


class JobQueue:
    """Orchestre l'enfilement et l'execution sequentielle de jobs."""

    def __init__(self) -> None:
        self._scheduler = _JobScheduler()
        self._worker = _JobWorker()
        self._records: dict[str, _JobRecord] = {}

    def enqueue(
        self,
        name: str,
        task: Callable[[ProgressCallback], T],
    ) -> str:
        """Ajoute un job en attente et retourne son identifiant."""
        job_id = str(uuid4())
        self._records[job_id] = _JobRecord(id=job_id, name=name, task=task)
        self._scheduler.schedule(job_id)
        return job_id

    def get_job(self, job_id: str) -> JobSnapshot:
        """Retourne une vue immuable de l'etat d'un job."""
        record = self._records[job_id]
        return JobSnapshot(
            id=record.id,
            name=record.name,
            status=record.status,
            progress=record.progress,
            result=record.result,
            error=record.error,
        )

    def cancel(self, job_id: str) -> None:
        """Annule un job en attente."""
        record = self._records[job_id]
        if record.status is not JobStatus.PENDING:
            return
        record.status = JobStatus.CANCELLED

    def run_next(self) -> JobSnapshot | None:
        """Execute le prochain job en attente de la file."""
        while True:
            job_id = self._scheduler.pop_next()
            if job_id is None:
                return None

            record = self._records[job_id]

            if record.status is JobStatus.CANCELLED:
                return self.get_job(job_id)

            if record.status is not JobStatus.PENDING:
                continue

            self._worker.run(record)

            return self.get_job(job_id)

    def list_jobs(self) -> list[JobSnapshot]:
        """Retourne l'etat de tous les jobs connus."""
        return [self.get_job(job_id) for job_id in self._records]
