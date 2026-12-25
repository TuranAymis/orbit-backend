"""Summarize analytics lines from the application log.

Usage: python -m app.analytics_report app.log
       some-log-command | python -m app.analytics_report
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from collections.abc import Iterable
from typing import Any

from app.core.analytics import (
    DISCOVER_VIEWED,
    EVENT_SCHEMA,
    FUNNELS,
    STREAM_NAME,
    AnalyticsEvent,
)

# Always part of the output, so the numbers are not read without their limits.
NOTES = (
    "discover_viewed does not include opening the Discover page in the web client, which "
    "loads GET /groups and GET /events; from the web only its nearby and city searches count.",
    "group_viewed and event_viewed count views from every page, so in group_discovery and "
    "event_discovery their ratio to discover_viewed is not a conversion rate and can exceed 1.",
)


def _parse_line(line: str) -> AnalyticsEvent | None:
    """Return the event on this line, or None for any other log line.

    Text before the JSON object, such as the "api-1  | " prefix of docker compose, is ignored.
    """
    try:
        data = json.loads(line[line.index("{"):])
        if data["logger"] != STREAM_NAME:
            return None
        return AnalyticsEvent(data["event"], data["properties"])
    except (ValueError, TypeError, KeyError, RecursionError):
        return None


def summarize(lines: Iterable[str]) -> dict[str, Any]:
    counts: Counter[str] = Counter()
    discover: Counter[str] = Counter()
    unreadable = 0
    for line in lines:
        event = _parse_line(line)
        if event is None:
            unreadable += STREAM_NAME in line
            continue
        counts[event.name] += 1
        if event.name == DISCOVER_VIEWED:
            for key, value in event.properties.items():
                if value is True:
                    discover[key] += 1
                elif isinstance(value, str):
                    discover[f"{key}_{value}"] += 1

    funnels: dict[str, list[dict[str, Any]]] = {}
    for name, steps in FUNNELS.items():
        rows: list[dict[str, Any]] = []
        for index, step in enumerate(steps):
            previous = counts[steps[index - 1]] if index else 0
            rows.append(
                {
                    "event": step,
                    "count": counts[step],
                    "ratio_to_previous": round(counts[step] / previous, 3) if previous else None,
                }
            )
        funnels[name] = rows

    return {
        "events": {name: counts[name] for name in EVENT_SCHEMA},
        "discover": dict(sorted(discover.items())),
        "funnels": funnels,
        "unreadable_analytics_lines": unreadable,
        "notes": list(NOTES),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize Orbit analytics log lines.")
    parser.add_argument("log_file", nargs="?", help="log file; standard input when omitted")
    args = parser.parse_args(argv)
    if args.log_file:
        with open(args.log_file, encoding="utf-8", errors="replace") as stream:
            summary = summarize(stream)
    else:
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
        summary = summarize(sys.stdin)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
