import json
import logging

from diee.logging_config import JsonLogFormatter, configure_logging


def test_json_formatter_emits_structured_unicode_message() -> None:
    record = logging.LogRecord(
        name="diee.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=10,
        msg="پردازش سند آغاز شد",
        args=(),
        exc_info=None,
    )

    result = JsonLogFormatter().format(record)
    payload = json.loads(result)

    assert payload["level"] == "INFO"
    assert payload["logger"] == "diee.test"
    assert payload["message"] == "پردازش سند آغاز شد"
    assert payload["timestamp"]


def test_json_formatter_includes_exception_details() -> None:
    try:
        raise ValueError("test exception")
    except ValueError:
        import sys
        exc_info = sys.exc_info()

    record = logging.LogRecord(
        name="diee.test",
        level=logging.ERROR,
        pathname=__file__,
        lineno=20,
        msg="operation failed",
        args=(),
        exc_info=exc_info,
    )

    payload = json.loads(JsonLogFormatter().format(record))

    assert payload["message"] == "operation failed"
    assert "ValueError: test exception" in payload["exception"]


def test_configure_logging_sets_requested_level(monkeypatch) -> None:
    root = logging.getLogger()
    original_level = root.level
    original_handlers = root.handlers[:]

    try:
        for handler in root.handlers[:]:
            root.removeHandler(handler)

        configure_logging("WARNING")

        assert root.level == logging.WARNING
        assert len(root.handlers) == 1
        assert isinstance(root.handlers[0].formatter, JsonLogFormatter)
    finally:
        for handler in root.handlers[:]:
            root.removeHandler(handler)
        for handler in original_handlers:
            root.addHandler(handler)
        root.setLevel(original_level)


def test_configure_logging_does_not_duplicate_existing_handler() -> None:
    root = logging.getLogger()
    original_level = root.level
    original_handlers = root.handlers[:]
    sentinel = logging.NullHandler()

    try:
        for handler in root.handlers[:]:
            root.removeHandler(handler)

        root.addHandler(sentinel)
        configure_logging("ERROR")

        assert root.level == logging.ERROR
        assert root.handlers == [sentinel]
    finally:
        for handler in root.handlers[:]:
            root.removeHandler(handler)
        for handler in original_handlers:
            root.addHandler(handler)
        root.setLevel(original_level)
