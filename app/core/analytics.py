"""Anonymous, first-party product analytics.

Every event has a fixed name and a fixed set of properties, and a property can only
be a bool or one of a few fixed literals. No user, group or event ID (not even a
hash), e-mail, IP address, free text or coordinate can be part of an event. Event
time is cut to the hour. The definitions are documented in ``docs/analytics.md``.
"""

from __future__ import annotations

import json
import logging
import sys
import threading
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Literal, Protocol, TextIO

STREAM_NAME = "orbit.analytics"

SIGNUP_COMPLETED = "signup_completed"
SIGNUP_VERIFIED = "signup_verified"
LOGIN_SUCCEEDED = "login_succeeded"
GROUP_VIEWED = "group_viewed"
GROUP_JOINED = "group_joined"
EVENT_VIEWED = "event_viewed"
EVENT_JOINED = "event_joined"
DISCOVER_VIEWED = "discover_viewed"

PropertyValue = bool | str
_BOOL: frozenset[PropertyValue] = frozenset({True, False})

# Event name -> property name -> allowed values. Every listed property is required.
EVENT_SCHEMA: Mapping[str, Mapping[str, frozenset[PropertyValue]]] = {
    SIGNUP_COMPLETED: {},
    SIGNUP_VERIFIED: {},
    LOGIN_SUCCEEDED: {},
    GROUP_VIEWED: {"is_member": _BOOL},
    GROUP_JOINED: {},
    EVENT_VIEWED: {"authenticated": _BOOL},
    EVENT_JOINED: {},
    DISCOVER_VIEWED: {
        "surface": frozenset({"feed", "nearby"}),
        "has_category": _BOOL,
        "has_city": _BOOL,
        "has_date": _BOOL,
        "has_results": _BOOL,
    },
}

CRITICAL_FUNNEL = "activation"
FUNNELS: Mapping[str, tuple[str, ...]] = {
    CRITICAL_FUNNEL: (SIGNUP_COMPLETED, SIGNUP_VERIFIED, GROUP_JOINED, EVENT_JOINED),
    "group_discovery": (DISCOVER_VIEWED, GROUP_VIEWED, GROUP_JOINED),
    "event_discovery": (DISCOVER_VIEWED, EVENT_VIEWED, EVENT_JOINED),
}

_logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class AnalyticsEvent:
    """A validated event. Anything outside ``EVENT_SCHEMA`` raises ``ValueError``."""

    name: str
    properties: Mapping[str, PropertyValue] = field(default_factory=dict)

    def __post_init__(self) -> None:
        schema = EVENT_SCHEMA.get(self.name)
        # Rejected names and values are not repeated in the message: they may be personal.
        if schema is None:
            raise ValueError("unknown analytics event")
        if not isinstance(self.properties, Mapping):
            raise ValueError("analytics properties must be a mapping")
        if set(self.properties) != set(schema):
            raise ValueError("analytics properties do not match the event schema")
        for key, value in self.properties.items():
            # The type check keeps 1 and 0 from passing as True and False.
            if type(value) not in (bool, str) or value not in schema[key]:
                raise ValueError("analytics property value is not allowed")


class AnalyticsSink(Protocol):
    """Where events go. A future provider is added by implementing this method."""

    def write(self, event: AnalyticsEvent) -> None: ...


class InMemoryAnalyticsSink:
    """Keeps events in a list, for tests."""

    def __init__(self) -> None:
        self.events: list[AnalyticsEvent] = []

    def write(self, event: AnalyticsEvent) -> None:
        self.events.append(event)


class JsonLineAnalyticsSink:
    """Writes one JSON object per line, to stderr unless a stream is given."""

    def __init__(self, stream: TextIO | None = None) -> None:
        self._stream = stream
        self._lock = threading.Lock()

    def write(self, event: AnalyticsEvent) -> None:
        hour = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
        line = json.dumps(
            {
                "logger": STREAM_NAME,
                "hour": hour.isoformat(),
                "event": event.name,
                "properties": dict(event.properties),
            },
            separators=(",", ":"),
        )
        stream = self._stream or sys.stderr
        with self._lock:
            stream.write(line + "\n")
            stream.flush()


_sink: AnalyticsSink | None = None


def set_analytics_sink(sink: AnalyticsSink | None) -> AnalyticsSink | None:
    """Install a sink (None turns analytics off) and return the previous one."""
    global _sink
    previous, _sink = _sink, sink
    return previous


def configure_analytics(mode: Literal["off", "log"]) -> None:
    set_analytics_sink(JsonLineAnalyticsSink() if mode == "log" else None)


def track(name: str, /, **properties: PropertyValue) -> None:
    """Record one event. Call it after the action succeeded; it never raises."""
    if _sink is None:
        return
    try:
        _sink.write(AnalyticsEvent(name, properties))
    except Exception as exc:  # noqa: BLE001 - analytics must never fail a request
        _logger.warning("Analytics event dropped (%s).", type(exc).__name__)
