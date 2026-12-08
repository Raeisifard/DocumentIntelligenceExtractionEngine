"""Job lifecycle domain model."""

from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Final


class JobStatus(StrEnum):
    QUEUED = "queued"
    VALIDATING = "validating"
    PROFILING = "profiling"
    EXTRACTING = "extracting"
    OCR_LAYOUT = "ocr_layout"
    VISION_DIAGRAM = "vision_diagram"
    RECONSTRUCTING = "reconstructing"
    QUALITY_CHECK = "quality_check"
    EXPORTING = "exporting"
    COMPLETED = "completed"
    COMPLETED_WITH_WARNINGS = "completed_with_warnings"
    FAILED = "failed"
    CANCELLED = "cancelled"


TERMINAL_STATUSES: Final[frozenset[JobStatus]] = frozenset(
    {
        JobStatus.COMPLETED,
        JobStatus.COMPLETED_WITH_WARNINGS,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    }
)

_ALLOWED_TRANSITIONS: Final[dict[JobStatus, frozenset[JobStatus]]] = {
    JobStatus.QUEUED: frozenset({JobStatus.VALIDATING, JobStatus.CANCELLED, JobStatus.FAILED}),
    JobStatus.VALIDATING: frozenset({JobStatus.PROFILING, JobStatus.FAILED, JobStatus.CANCELLED}),
    JobStatus.PROFILING: frozenset({JobStatus.EXTRACTING, JobStatus.FAILED, JobStatus.CANCELLED}),
    JobStatus.EXTRACTING: frozenset(
        {JobStatus.OCR_LAYOUT, JobStatus.VISION_DIAGRAM, JobStatus.RECONSTRUCTING,
         JobStatus.QUALITY_CHECK, JobStatus.FAILED, JobStatus.CANCELLED}
    ),
    JobStatus.OCR_LAYOUT: frozenset(
        {JobStatus.VISION_DIAGRAM, JobStatus.RECONSTRUCTING, JobStatus.QUALITY_CHECK,
         JobStatus.FAILED, JobStatus.CANCELLED}
    ),
    JobStatus.VISION_DIAGRAM: frozenset(
        {JobStatus.RECONSTRUCTING, JobStatus.QUALITY_CHECK, JobStatus.FAILED, JobStatus.CANCELLED}
    ),
    JobStatus.RECONSTRUCTING: frozenset(
        {JobStatus.QUALITY_CHECK, JobStatus.FAILED, JobStatus.CANCELLED}
    ),
    JobStatus.QUALITY_CHECK: frozenset(
        {JobStatus.EXPORTING, JobStatus.FAILED, JobStatus.CANCELLED}
    ),
    JobStatus.EXPORTING: frozenset(
        {JobStatus.COMPLETED, JobStatus.COMPLETED_WITH_WARNINGS, JobStatus.FAILED,
         JobStatus.CANCELLED}
    ),
}


@dataclass(frozen=True, slots=True)
class Job:
    id: str
    status: JobStatus
    progress: int
    created_at: datetime
    updated_at: datetime
    source_filename: str | None = None
    source_sha256: str | None = None
    current_stage: str | None = None
    error_code: str | None = None
    error_message: str | None = None

    def transition(
        self,
        target: JobStatus,
        *,
        progress: int | None = None,
        current_stage: str | None = None,
        error_code: str | None = None,
        error_message: str | None = None,
    ) -> "Job":
        if target not in _ALLOWED_TRANSITIONS.get(self.status, frozenset()):
            raise ValueError(f"Invalid job transition: {self.status.value} -> {target.value}")
        next_progress = self.progress if progress is None else progress
        if not self.progress <= next_progress <= 100:
            raise ValueError("Job progress must be monotonic and between 0 and 100")
        if target in {JobStatus.COMPLETED, JobStatus.COMPLETED_WITH_WARNINGS}:
            next_progress = 100
        now = datetime.now(UTC)
        return Job(
            id=self.id,
            status=target,
            progress=next_progress,
            created_at=self.created_at,
            updated_at=now,
            source_filename=self.source_filename,
            source_sha256=self.source_sha256,
            current_stage=current_stage or target.value,
            error_code=error_code,
            error_message=error_message,
        )


def utc_now() -> datetime:
    return datetime.now(UTC)
