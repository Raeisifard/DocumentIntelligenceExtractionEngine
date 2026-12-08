"""SQLite implementation of the local job repository."""

import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from diee.domain.jobs import Job, JobStatus, utc_now


class SQLiteJobRepository:
    """Small repository adapter; SQLite remains behind this interface."""

    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def _connect(self) -> sqlite3.Connection:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.database_path, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self) -> None:
        with closing(self._connect()) as connection:
            with connection:
                connection.execute("PRAGMA journal_mode = WAL")
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS jobs (
                        id TEXT PRIMARY KEY,
                        status TEXT NOT NULL,
                        progress INTEGER NOT NULL CHECK(progress BETWEEN 0 AND 100),
                        source_filename TEXT,
                        source_sha256 TEXT,
                        current_stage TEXT,
                        error_code TEXT,
                        error_message TEXT,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                    """
                )
                connection.execute(
                    "CREATE INDEX IF NOT EXISTS idx_jobs_created_at ON jobs(created_at DESC)"
                )

    def create(
        self,
        source_filename: str | None = None,
        source_sha256: str | None = None,
    ) -> Job:
        now = utc_now()
        job = Job(
            id=str(uuid4()),
            status=JobStatus.QUEUED,
            progress=0,
            created_at=now,
            updated_at=now,
            source_filename=source_filename,
            source_sha256=source_sha256,
            current_stage=JobStatus.QUEUED.value,
        )

        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    """
                    INSERT INTO jobs (
                        id, status, progress, source_filename, source_sha256, current_stage,
                        created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        job.id,
                        job.status.value,
                        job.progress,
                        job.source_filename,
                        job.source_sha256,
                        job.current_stage,
                        job.created_at.isoformat(),
                        job.updated_at.isoformat(),
                    ),
                )

        return job

    def get(self, job_id: str) -> Job | None:
        with closing(self._connect()) as connection:
            with connection:
                row = connection.execute(
                    "SELECT * FROM jobs WHERE id = ?",
                    (job_id,),
                ).fetchone()

        return self._to_job(row) if row else None

    def update(self, job: Job) -> None:
        with closing(self._connect()) as connection:
            with connection:
                cursor = connection.execute(
                    """
                    UPDATE jobs SET status=?, progress=?, current_stage=?, error_code=?,
                        error_message=?, updated_at=? WHERE id=?
                    """,
                    (
                        job.status.value,
                        job.progress,
                        job.current_stage,
                        job.error_code,
                        job.error_message,
                        job.updated_at.isoformat(),
                        job.id,
                    ),
                )

                if cursor.rowcount != 1:
                    raise KeyError(f"Job not found: {job.id}")

    @staticmethod
    def _to_job(row: sqlite3.Row) -> Job:
        return Job(
            id=row["id"],
            status=JobStatus(row["status"]),
            progress=row["progress"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
            source_filename=row["source_filename"],
            source_sha256=row["source_sha256"],
            current_stage=row["current_stage"],
            error_code=row["error_code"],
            error_message=row["error_message"],
        )
