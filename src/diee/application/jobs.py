"""Job lifecycle use cases."""

from diee.domain.jobs import Job, JobStatus
from diee.storage.sqlite_jobs import SQLiteJobRepository


class JobService:
    def __init__(self, repository: SQLiteJobRepository) -> None:
        self.repository = repository

    def create_job(
        self, source_filename: str | None = None, source_sha256: str | None = None
    ) -> Job:
        return self.repository.create(source_filename, source_sha256)

    def get_job(self, job_id: str) -> Job | None:
        return self.repository.get(job_id)

    def transition_job(
        self,
        job_id: str,
        target: JobStatus,
        *,
        progress: int | None = None,
        error_code: str | None = None,
        error_message: str | None = None,
    ) -> Job:
        current = self.repository.get(job_id)
        if current is None:
            raise KeyError(f"Job not found: {job_id}")
        updated = current.transition(
            target,
            progress=progress,
            error_code=error_code,
            error_message=error_message,
        )
        self.repository.update(updated)
        return updated
