from datetime import UTC, datetime

import pytest

from diee.domain.jobs import Job, JobStatus


def make_job() -> Job:
    now = datetime.now(UTC)
    return Job(
        id="job-1",
        status=JobStatus.QUEUED,
        progress=0,
        created_at=now,
        updated_at=now,
    )


def test_job_transition_is_valid_and_monotonic() -> None:
    job = make_job().transition(JobStatus.VALIDATING, progress=10)
    job = job.transition(JobStatus.PROFILING, progress=20)
    assert job.status is JobStatus.PROFILING
    assert job.progress == 20


def test_job_rejects_skipped_stage() -> None:
    with pytest.raises(ValueError, match="Invalid job transition"):
        make_job().transition(JobStatus.COMPLETED)


def test_job_rejects_progress_regression() -> None:
    job = make_job().transition(JobStatus.VALIDATING, progress=40)
    with pytest.raises(ValueError, match="monotonic"):
        job.transition(JobStatus.PROFILING, progress=20)


def test_terminal_job_cannot_restart() -> None:
    job = make_job().transition(JobStatus.CANCELLED)
    with pytest.raises(ValueError, match="Invalid job transition"):
        job.transition(JobStatus.VALIDATING)


@pytest.mark.parametrize(
    "target",
    [JobStatus.COMPLETED, JobStatus.COMPLETED_WITH_WARNINGS],
)
def test_completed_job_always_has_full_progress(target: JobStatus) -> None:
    from dataclasses import replace

    exporting_job = replace(
        make_job(),
        status=JobStatus.EXPORTING,
        progress=80,
    )

    completed = exporting_job.transition(target, progress=90)

    assert completed.status is target
    assert completed.progress == 100
