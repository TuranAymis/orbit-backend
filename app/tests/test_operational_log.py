"""Unit tests for dependency-free operational logging. Synthetic app only; no database."""

import io
import json
import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.operational_log import (
    HTTP_REQUEST,
    OPS_LOGGER_NAME,
    UNHANDLED_ERROR,
    OperationalJsonFormatter,
    OperationalLogMiddleware,
    configure_operational_logging,
    log_event,
)

SECRET_PATH_VALUE = "tok-SYNTHETIC-7f3a"
SECRET_ERROR_TEXT = "db password SYNTHETIC-pw-91"


@pytest.fixture
def captured():
    """Route ops records to an in-memory stream, one JSON line per record.

    The logger's existing handlers are detached for the test and restored afterwards,
    so no handler bound to this buffer is left behind.
    """
    stream = io.StringIO()
    logger = logging.getLogger(OPS_LOGGER_NAME)
    original_handlers = list(logger.handlers)
    original_level = logger.level
    original_propagate = logger.propagate
    original_disabled = logger.disabled
    for handler in original_handlers:
        logger.removeHandler(handler)
    test_handler = logging.StreamHandler(stream)
    test_handler.setFormatter(OperationalJsonFormatter())
    logger.addHandler(test_handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    # alembic/env.py calls logging.config.fileConfig, which disables existing loggers
    # (disable_existing_loggers defaults to True). Earlier DB tests run migrations in this
    # process, so re-enable the logger for this test only; the flag is restored afterwards.
    logger.disabled = False
    try:
        yield stream
    finally:
        logger.disabled = original_disabled
        logger.removeHandler(test_handler)
        for handler in original_handlers:
            logger.addHandler(handler)
        logger.setLevel(original_level)
        logger.propagate = original_propagate


def _lines(stream: io.StringIO) -> list[dict]:
    return [json.loads(line) for line in stream.getvalue().splitlines() if line.strip()]


def test_formatter_writes_only_fixed_fields_and_no_free_text(captured) -> None:
    log_event(HTTP_REQUEST, method="GET", status_code=200, duration_ms=12.345)

    [record] = _lines(captured)
    assert set(record) == {"ts", "level", "logger", "event", "method", "status_code", "duration_ms"}
    assert record["event"] == HTTP_REQUEST
    assert record["logger"] == OPS_LOGGER_NAME
    assert record["level"] == "INFO"
    assert record["duration_ms"] == 12.3
    assert record["ts"].endswith("+00:00")


def test_unknown_fields_are_dropped_before_they_reach_the_log(captured) -> None:
    log_event(
        HTTP_REQUEST,
        method="POST",
        status_code=201,
        email="someone@example.invalid",
        password="SYNTHETIC",
        authorization="Bearer SYNTHETIC",
        path="/users/123",
    )

    [record] = _lines(captured)
    assert "email" not in record and "password" not in record
    assert "authorization" not in record and "path" not in record
    assert "SYNTHETIC" not in captured.getvalue()


def test_malformed_numeric_field_is_dropped_without_failing(captured) -> None:
    log_event(HTTP_REQUEST, method="GET", status_code="not-a-number", duration_ms=10**400)
    log_event(HTTP_REQUEST, method="GET", status_code=10**5000, duration_ms=1)

    first, second = _lines(captured)
    assert "status_code" not in first and "duration_ms" not in first
    assert "status_code" not in second
    assert second["duration_ms"] == 1.0


def test_unknown_event_names_are_rejected() -> None:
    with pytest.raises(ValueError):
        log_event("free text message with an email a@b.c")
    with pytest.raises(ValueError):
        log_event(["unhashable"])  # type: ignore[arg-type]


def test_only_info_and_error_levels_are_accepted() -> None:
    with pytest.raises(ValueError):
        log_event(HTTP_REQUEST, level=logging.WARNING)
    with pytest.raises(ValueError):
        log_event(HTTP_REQUEST, level=25)
    with pytest.raises(ValueError):
        log_event(HTTP_REQUEST, level=20.0)  # equals INFO, but Logger.log rejects floats
    with pytest.raises(ValueError):
        log_event(HTTP_REQUEST, level=[])  # type: ignore[arg-type]


def test_method_is_restricted_to_known_verbs(captured) -> None:
    log_event(HTTP_REQUEST, method="GET\nINJECTED", status_code=200, duration_ms=1)

    [record] = _lines(captured)
    assert record["method"] == "OTHER"
    assert "INJECTED" not in captured.getvalue()


def test_error_type_must_be_an_identifier(captured) -> None:
    log_event(UNHANDLED_ERROR, level=logging.ERROR, method="GET", status_code=500,
              duration_ms=1, error_type="ValueError: " + SECRET_ERROR_TEXT)

    [record] = _lines(captured)
    assert record["error_type"] == "Unknown"
    assert SECRET_ERROR_TEXT not in captured.getvalue()


def test_error_type_must_end_with_a_known_exception_suffix(captured) -> None:
    log_event(UNHANDLED_ERROR, level=logging.ERROR, method="GET", status_code=500,
              duration_ms=1, error_type="SyntheticSecret91")

    [record] = _lines(captured)
    assert record["error_type"] == "Unknown"


def test_non_finite_duration_is_dropped_and_output_stays_valid_json(captured) -> None:
    log_event(HTTP_REQUEST, method="GET", status_code=200, duration_ms=float("nan"))
    logging.getLogger(OPS_LOGGER_NAME).info(
        "x", extra={"event": ["unhashable"], "duration_ms": float("inf")}
    )

    records = _lines(captured)
    assert "duration_ms" not in records[0]
    assert records[1]["event"] == "unknown"
    assert "duration_ms" not in records[1]
    assert "NaN" not in captured.getvalue() and "Infinity" not in captured.getvalue()


def test_descendant_logger_name_is_never_written(captured) -> None:
    logging.getLogger(f"{OPS_LOGGER_NAME}.child").info("x", extra={"event": HTTP_REQUEST})

    [record] = _lines(captured)
    assert record["logger"] == OPS_LOGGER_NAME


def test_direct_logger_calls_are_cleaned_by_the_formatter(captured) -> None:
    # Bypasses log_event on purpose: the formatter is the last gate before stderr.
    logging.getLogger(OPS_LOGGER_NAME).info(
        "free text with SYNTHETIC email a@b.invalid",
        extra={"event": "arbitrary text", "method": "GET\nX", "status_code": "not-a-number",
               "duration_ms": 1.0},
    )

    [record] = _lines(captured)
    assert record["event"] == "unknown"
    assert record["method"] == "OTHER"
    assert "status_code" not in record
    assert "SYNTHETIC" not in captured.getvalue()


def test_configure_is_idempotent() -> None:
    logger = logging.getLogger(OPS_LOGGER_NAME)
    original_handlers = list(logger.handlers)
    original_level = logger.level
    original_propagate = logger.propagate
    try:
        for handler in original_handlers:
            logger.removeHandler(handler)
        configure_operational_logging(stream=io.StringIO())
        count = len(logger.handlers)
        configure_operational_logging(stream=io.StringIO())
        assert len(logger.handlers) == count == 1
        assert logger.propagate is False
    finally:
        for handler in list(logger.handlers):
            logger.removeHandler(handler)
        for handler in original_handlers:
            logger.addHandler(handler)
        logger.setLevel(original_level)
        logger.propagate = original_propagate


def _app_for_middleware() -> FastAPI:
    app = FastAPI()
    app.add_middleware(OperationalLogMiddleware)

    @app.get("/ok/{item}")
    def ok(item: str) -> dict[str, str]:
        return {"item": item}

    @app.get("/boom")
    def boom() -> None:
        raise RuntimeError(SECRET_ERROR_TEXT)

    return app


def test_middleware_logs_request_without_path_or_query(captured) -> None:
    client = TestClient(_app_for_middleware())
    response = client.get(f"/ok/{SECRET_PATH_VALUE}?token={SECRET_PATH_VALUE}")

    assert response.status_code == 200
    [record] = _lines(captured)
    assert record["event"] == HTTP_REQUEST
    assert record["method"] == "GET"
    assert record["status_code"] == 200
    assert record["duration_ms"] >= 0
    assert SECRET_PATH_VALUE not in captured.getvalue()


def test_middleware_records_unhandled_exception_class_only(captured) -> None:
    client = TestClient(_app_for_middleware(), raise_server_exceptions=False)
    response = client.get("/boom")

    assert response.status_code == 500
    records = _lines(captured)
    # Exactly one line per request: the error line replaces http_request for this request.
    assert [r["event"] for r in records] == [UNHANDLED_ERROR]
    error = records[0]
    assert error["level"] == "ERROR"
    assert error["error_type"] == "RuntimeError"
    assert error["status_code"] == 500
    assert SECRET_ERROR_TEXT not in captured.getvalue()
