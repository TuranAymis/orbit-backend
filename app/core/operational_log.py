"""Dependency-free operational logging for the Orbit API.

Writes one JSON object per line to stderr through the ``orbit.ops`` logger. Only
fixed event names and whitelisted scalar fields are written. Free-text messages,
request paths, query strings, headers, cookies, bodies, tokens and e-mail
addresses are not part of any event this module defines: the middleware never reads
them, and any such value passed to ``log_event`` is dropped before output.
"""

from __future__ import annotations

import json
import logging
import math
import sys
import time
from datetime import UTC, datetime

from starlette.types import ASGIApp, Message, Receive, Scope, Send

OPS_LOGGER_NAME = "orbit.ops"
HTTP_REQUEST = "http_request"
UNHANDLED_ERROR = "unhandled_error"
EVENTS = frozenset({HTTP_REQUEST, UNHANDLED_ERROR})

_ALLOWED_LEVELS = frozenset({logging.INFO, logging.ERROR})
_KNOWN_METHODS = frozenset({"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"})
_MAX_ERROR_TYPE_LENGTH = 80
_ERROR_SUFFIXES = ("Error", "Exception", "Warning")
_HANDLER_MARKER = "_orbit_operational_handler"


def _clean_field(key: str, value: object) -> object | None:
    """Return a safe value for a whitelisted field, or None to drop it."""
    if key == "method":
        text = str(value).upper()
        return text if text in _KNOWN_METHODS else "OTHER"
    if key == "status_code":
        code = int(value)  # type: ignore[call-overload]
        # HTTP status codes only; anything else (including huge integers) is dropped.
        return code if 100 <= code <= 599 else None
    if key == "duration_ms":
        number = float(value)  # type: ignore[arg-type]
        # NaN and Infinity are not valid JSON; such a value is dropped.
        return round(number, 1) if math.isfinite(number) else None
    if key == "error_type":
        name = str(value)
        # Only exception class names are written: identifiers ending in a known suffix.
        # Arbitrary identifiers are still possible if a caller passes them; the rule
        # is a guard against free text, not a proof for every possible class name.
        if (
            name.isidentifier()
            and len(name) <= _MAX_ERROR_TYPE_LENGTH
            and name.endswith(_ERROR_SUFFIXES)
        ):
            return name
        return "Unknown"
    return None


_WHITELIST = frozenset({"method", "status_code", "duration_ms", "error_type"})


class OperationalJsonFormatter(logging.Formatter):
    """Renders records from the ops logger as compact JSON. Free text is never written."""

    def format(self, record: logging.LogRecord) -> str:
        # Records may come from direct logger calls, not only log_event, so every
        # value is cleaned here too. The formatter is the last gate before stderr.
        event = getattr(record, "event", None)
        payload: dict[str, object] = {
            "ts": datetime.fromtimestamp(record.created, tz=UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname if record.levelno in _ALLOWED_LEVELS else "INFO",
            # Fixed name: a descendant logger name is never written.
            "logger": OPS_LOGGER_NAME,
            "event": event if isinstance(event, str) and event in EVENTS else "unknown",
        }
        for key in _WHITELIST:
            if hasattr(record, key):
                try:
                    cleaned = _clean_field(key, getattr(record, key))
                except Exception:  # noqa: BLE001 - a bad value is dropped, not raised
                    cleaned = None
                if cleaned is not None:
                    payload[key] = cleaned
        return json.dumps(payload, ensure_ascii=True, separators=(",", ":"))


def log_event(event: str, *, level: int = logging.INFO, **fields: object) -> None:
    """Emit one operational event. Unknown events are rejected; unknown fields are dropped.

    This is the approved entry point. Direct calls to the ``orbit.ops`` logger bypass
    this function; the formatter still cleans them, but they are not an approved path.
    """
    if not isinstance(event, str) or event not in EVENTS:
        raise ValueError(f"unknown operational event: {event!r}")
    # Type check first: 20.0 equals logging.INFO but is rejected by Logger.log, and an
    # unhashable value would raise TypeError from the membership test.
    if not (isinstance(level, int) and not isinstance(level, bool) and level in _ALLOWED_LEVELS):
        raise ValueError(f"unsupported operational level: {level!r}")
    extra: dict[str, object] = {"event": event}
    for key, value in fields.items():
        if key in _WHITELIST and value is not None:
            try:
                cleaned = _clean_field(key, value)
            except Exception:  # noqa: BLE001 - logging must never fail the caller
                # A malformed value is dropped; logging must never fail the request.
                continue
            if cleaned is not None:
                extra[key] = cleaned
    logging.getLogger(OPS_LOGGER_NAME).log(level, event, extra=extra)


def configure_operational_logging(stream=None) -> logging.Logger:
    """Attach the JSON handler to the ops logger once. Safe to call repeatedly."""
    logger = logging.getLogger(OPS_LOGGER_NAME)
    logger.setLevel(logging.INFO)
    # Keep JSON lines free of text from other handlers: do not propagate to root.
    logger.propagate = False
    if not any(getattr(handler, _HANDLER_MARKER, False) for handler in logger.handlers):
        handler = logging.StreamHandler(stream or sys.stderr)
        handler.setFormatter(OperationalJsonFormatter())
        setattr(handler, _HANDLER_MARKER, True)
        logger.addHandler(handler)
    return logger


class OperationalLogMiddleware:
    """Pure ASGI middleware: one line per HTTP request, and one error line per unhandled exception.

    Only the method, status code, duration and exception class are recorded.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        started = time.perf_counter()
        method = scope.get("method", "")
        status: dict[str, int | None] = {"code": None}

        async def send_with_status(message: Message) -> None:
            # Record the status only after the server accepted it, so a failed send
            # is not logged as a status the client never received.
            await send(message)
            if message["type"] == "http.response.start":
                status["code"] = int(message["status"])

        try:
            await self.app(scope, receive, send_with_status)
        except Exception as exc:
            # An exception replaces the normal http_request line for this request, so
            # each request yields exactly one line. If the response had already started,
            # the status that actually reached the client is kept; otherwise it is 500.
            log_event(
                UNHANDLED_ERROR,
                level=logging.ERROR,
                method=method,
                status_code=status["code"] or 500,
                duration_ms=(time.perf_counter() - started) * 1000,
                error_type=type(exc).__name__,
            )
            raise

        log_event(
            HTTP_REQUEST,
            method=method,
            status_code=status["code"] or 500,
            duration_ms=(time.perf_counter() - started) * 1000,
        )
