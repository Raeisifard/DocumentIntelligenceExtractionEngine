from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from diee.application.jobs import JobService
from diee.domain.jobs import Job, JobStatus


def make_job() -> Job:
    now = datetime.now(UTC)
    return Job(
        id="job-service-test",
        status=JobStatus.QUEUED,
        progress=0,
        created_at=now,
        updated_at=now,
        source_filename="sample.pdf",
        source_sha256="a" * 64,
        current_stage=JobStatus.QUEUED.value,
    )


def test_create_job_delegates_to_repository() -> None:
    repository = Mock()
    expected = make_job()
    repository.create.return_value = expected
    service = JobService(repository)

    result = service.create_job("sample.pdf", "a" * 64)

    assert result is expected
    repository.create.assert_called_once_with("sample.pdf", "a" * 64)


def test_get_job_delegates_to_repository() -> None:
    repository = Mock()
    expected = make_job()
    repository.get.return_value = expected
    service = JobService(repository)

    result = service.get_job(expected.id)

    assert result is expected
    repository.get.assert_called_once_with(expected.id)


def test_get_job_returns_none_when_missing() -> None:
    repository = Mock()
    repository.get.return_value = None
    service = JobService(repository)

    assert service.get_job("missing") is None


def test_transition_job_persists_valid_transition() -> None:
    repository = Mock()
    repository.get.return_value = make_job()
    service = JobService(repository)

    result = service.transition_job(
        "job-service-test",
        JobStatus.VALIDATING,
        progress=15,
    )

    assert result.status is JobStatus.VALIDATING
    assert result.progress == 15
    repository.update.assert_called_once_with(result)


def test_transition_job_preserves_error_details() -> None:
    repository = Mock()
    repository.get.return_value = make_job()
    service = JobService(repository)

    result = service.transition_job(
        "job-service-test",
        JobStatus.FAILED,
        error_code="VALIDATION_FAILED",
        error_message="Invalid document",
    )

    assert result.status is JobStatus.FAILED
    assert result.error_code == "VALIDATION_FAILED"
    assert result.error_message == "Invalid document"
    repository.update.assert_called_once_with(result)


def test_transition_missing_job_raises_key_error() -> None:
    repository = Mock()
    repository.get.return_value = None
    service = JobService(repository)

    with pytest.raises(KeyError, match="Job not found"):
        service.transition_job("missing", JobStatus.VALIDATING)

    repository.update.assert_not_called()


def test_invalid_transition_does_not_update_repository() -> None:
    repository = Mock()
    repository.get.return_value = make_job()
    service = JobService(repository)

    with pytest.raises(ValueError, match="Invalid job transition"):
        service.transition_job("job-service-test", JobStatus.COMPLETED)

    repository.update.assert_not_called()


def test_progress_regression_does_not_update_repository() -> None:
    repository = Mock()
    current = make_job().transition(JobStatus.VALIDATING, progress=50)
    repository.get.return_value = current
    service = JobService(repository)

    with pytest.raises(ValueError, match="monotonic"):
        service.transition_job(
            current.id,
            JobStatus.PROFILING,
            progress=20,
        )

    repository.update.assert_not_called()
