"""Unit tests for the analytics events, sinks and summary. No database."""

import io
import json
import re

import pytest

from app import analytics_report
from app.core import analytics
from app.core.config import Settings

DISCOVER = {
    "surface": "feed",
    "has_category": True,
    "has_city": False,
    "has_date": False,
    "has_results": True,
}


@pytest.fixture(autouse=True)
def restore_sink():
    previous = analytics.set_analytics_sink(None)
    yield
    analytics.set_analytics_sink(previous)


def test_json_line_has_only_fixed_fields_and_an_hourly_time() -> None:
    stream = io.StringIO()
    analytics.set_analytics_sink(analytics.JsonLineAnalyticsSink(stream))

    analytics.track(analytics.DISCOVER_VIEWED, **DISCOVER)

    [line] = stream.getvalue().splitlines()
    record = json.loads(line)
    assert set(record) == {"logger", "hour", "event", "properties"}
    assert record["logger"] == analytics.STREAM_NAME
    assert record["event"] == "discover_viewed"
    assert record["properties"] == DISCOVER
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:00:00\+00:00", record["hour"])


@pytest.mark.parametrize(
    ("name", "properties"),
    [
        ("someone@example.invalid", {}),
        (analytics.LOGIN_SUCCEEDED, {"user_id": "SYNTHETIC"}),
        (analytics.GROUP_VIEWED, {}),
        (analytics.GROUP_VIEWED, {"is_member": "SYNTHETIC"}),
        (analytics.GROUP_VIEWED, {"is_member": 1}),
        (analytics.GROUP_VIEWED, {"is_member": None}),
        (analytics.GROUP_VIEWED, {"is_member": ["SYNTHETIC"]}),
        (analytics.DISCOVER_VIEWED, {**DISCOVER, "surface": "SYNTHETIC"}),
        (analytics.DISCOVER_VIEWED, {**DISCOVER, "city": "SYNTHETIC"}),
    ],
)
def test_anything_outside_the_schema_is_dropped_without_leaking(name, properties, monkeypatch):
    sink = analytics.InMemoryAnalyticsSink()
    warnings: list[str] = []
    analytics.set_analytics_sink(sink)
    monkeypatch.setattr(
        analytics._logger, "warning", lambda message, *args: warnings.append(message % args)
    )

    analytics.track(name, **properties)

    assert sink.events == []
    assert warnings == ["Analytics event dropped (ValueError)."]
    with pytest.raises(ValueError) as error:
        analytics.AnalyticsEvent(name, properties)
    assert "SYNTHETIC" not in str(error.value) and "@" not in str(error.value)


def test_no_event_defines_an_identifier_or_free_text_property() -> None:
    for schema in analytics.EVENT_SCHEMA.values():
        for key, allowed in schema.items():
            assert key == "surface" or key.startswith(("is_", "has_")) or key == "authenticated"
            assert allowed == {True, False} or allowed == {"feed", "nearby"}


def test_failing_sink_never_reaches_the_caller() -> None:
    class BrokenSink:
        def write(self, event: analytics.AnalyticsEvent) -> None:
            raise OSError("sink is down")

    analytics.set_analytics_sink(BrokenSink())

    analytics.track(analytics.LOGIN_SUCCEEDED)


def test_mode_selects_the_sink(capsys) -> None:
    analytics.configure_analytics("off")
    analytics.track(analytics.LOGIN_SUCCEEDED)
    assert capsys.readouterr().err == ""

    analytics.configure_analytics("log")
    analytics.track(analytics.LOGIN_SUCCEEDED)
    assert json.loads(capsys.readouterr().err)["event"] == "login_succeeded"


def test_mode_setting_rejects_unknown_values() -> None:
    assert Settings(_env_file=None, ANALYTICS_MODE="off").ANALYTICS_MODE == "off"
    with pytest.raises(ValueError):
        Settings(_env_file=None, ANALYTICS_MODE="vendor")


def test_funnels_use_only_defined_events() -> None:
    assert analytics.FUNNELS[analytics.CRITICAL_FUNNEL] == (
        "signup_completed", "signup_verified", "group_joined", "event_joined",
    )
    for steps in analytics.FUNNELS.values():
        assert set(steps) <= set(analytics.EVENT_SCHEMA)


def test_summary_counts_events_discover_usage_and_funnel_ratios(tmp_path, capsys) -> None:
    stream = io.StringIO()
    analytics.set_analytics_sink(analytics.JsonLineAnalyticsSink(stream))
    for name, times in (
        (analytics.SIGNUP_COMPLETED, 4),
        (analytics.SIGNUP_VERIFIED, 3),
        (analytics.GROUP_JOINED, 1),
    ):
        for _ in range(times):
            analytics.track(name)
    analytics.track(analytics.DISCOVER_VIEWED, **DISCOVER)
    analytics.track(
        analytics.DISCOVER_VIEWED, **{**DISCOVER, "surface": "nearby", "has_results": False}
    )
    stream.write(
        "INFO: plain server text\n"
        "[]\n"
        "17\n"
        '{"logger":"orbit.ops","event":"http_request"}\n'
        '{"logger":"orbit.analytics","event":"made_up","properties":{}}\n'
        '{"logger":"orbit.analytics","event":["x"],"properties":null}\n'
    )
    log_file = tmp_path / "app.log"
    log_file.write_text(stream.getvalue(), encoding="utf-8")

    assert analytics_report.main([str(log_file)]) == 0

    summary = json.loads(capsys.readouterr().out)
    assert summary["events"]["signup_completed"] == 4
    assert summary["events"]["login_succeeded"] == 0
    assert sum(summary["events"].values()) == 10
    assert summary["discover"] == {
        "has_category": 2, "has_results": 1, "surface_feed": 1, "surface_nearby": 1,
    }
    assert summary["funnels"]["activation"] == [
        {"event": "signup_completed", "count": 4, "ratio_to_previous": None},
        {"event": "signup_verified", "count": 3, "ratio_to_previous": 0.75},
        {"event": "group_joined", "count": 1, "ratio_to_previous": 0.333},
        {"event": "event_joined", "count": 0, "ratio_to_previous": 0.0},
    ]
