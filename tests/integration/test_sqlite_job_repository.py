from diee.domain.jobs import JobStatus
from diee.storage.sqlite_jobs import SQLiteJobRepository


def test_job_repository_persists_lifecycle(tmp_path) -> None:
    repository = SQLiteJobRepository(tmp_path / "jobs.sqlite3")
    repository.initialize()

    created = repository.create("sample.pdf", "a" * 64)
    assert created.status is JobStatus.QUEUED

    updated = created.transition(JobStatus.VALIDATING, progress=10)
    repository.update(updated)

    loaded = repository.get(created.id)
    assert loaded is not None
    assert loaded.status is JobStatus.VALIDATING
    assert loaded.progress == 10
    assert loaded.source_filename == "sample.pdf"
    assert loaded.source_sha256 == "a" * 64
