import sqlite3

import pytest

from diee.storage.sqlite_jobs import SQLiteJobRepository


@pytest.mark.parametrize("operation", ["initialize", "create", "get", "update"])
def test_repository_closes_connection_after_operation(
    tmp_path,
    monkeypatch,
    operation: str,
) -> None:
    repository = SQLiteJobRepository(tmp_path / "jobs.sqlite3")

    if operation != "initialize":
        repository.initialize()

    created = None
    if operation in {"get", "update"}:
        created = repository.create("sample.pdf", "a" * 64)

    original_connect = repository._connect
    connections = []

    def tracked_connect():
        connection = original_connect()
        connections.append(connection)
        return connection

    monkeypatch.setattr(repository, "_connect", tracked_connect)

    if operation == "initialize":
        repository.initialize()
    elif operation == "create":
        repository.create("sample.pdf", "a" * 64)
    elif operation == "get":
        repository.get(created.id)
    elif operation == "update":
        repository.update(created)

    assert len(connections) == 1

    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        connections[0].execute("SELECT 1")