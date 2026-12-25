"""The API records each analytics event once, only on success, and without personal data."""

import io
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from app.core import analytics
from app.crud import event as event_crud
from app.crud import group as group_crud
from app.crud import membership as membership_crud
from app.utils.enums import MembershipRole, MembershipStatus

PASSWORD = "Password123!"


@pytest.fixture
def sink():
    memory = analytics.InMemoryAnalyticsSink()
    previous = analytics.set_analytics_sink(memory)
    yield memory
    analytics.set_analytics_sink(previous)


@pytest.fixture
def community(db_session, make_user):
    owner = make_user("analytics-owner@example.com")
    group = group_crud.create_group(
        db_session, name="Analytics Group", description="d", cover_image_url=None,
        category="Music", location="Istanbul", owner_id=owner.id,
    )
    start = datetime.now(UTC) + timedelta(days=1)
    event = event_crud.create_event(
        db_session, group_id=group.id, title="Analytics Event", description="d",
        cover_image_url=None, location="Istanbul", city="Istanbul",
        latitude=41.01234, longitude=28.98765,
        start_time=start, end_time=start + timedelta(hours=2),
    )
    return group, event


def _taken(sink) -> list[tuple[str, dict]]:
    """Return the events recorded so far and clear them."""
    events = [(event.name, dict(event.properties)) for event in sink.events]
    sink.events.clear()
    return events


def test_signup_and_login(client, sink, sent_verification_codes) -> None:
    credentials = {"email": "analytics-new@example.com", "password": PASSWORD}

    registered = client.post("/auth/register", json={**credentials, "full_name": "New User"})
    assert registered.status_code == 201
    assert _taken(sink) == [("signup_completed", {})]

    assert client.post("/auth/login", json=credentials).status_code == 403  # not verified yet
    assert client.post(
        "/auth/register", json={**credentials, "full_name": "New User"}
    ).status_code == 409
    verification = {"email": credentials["email"], "code": sent_verification_codes[-1][1]}
    wrong_code = "000000" if verification["code"] != "000000" else "111111"
    assert client.post(
        "/auth/verify-email", json={**verification, "code": wrong_code}
    ).status_code == 400
    assert _taken(sink) == []

    assert client.post("/auth/verify-email", json=verification).status_code == 200
    assert client.post("/auth/verify-email", json=verification).status_code == 200
    assert _taken(sink) == [("signup_verified", {})]

    wrong = client.post("/auth/login", json={**credentials, "password": "Wrong123!"})
    assert wrong.status_code == 401
    assert _taken(sink) == []
    assert client.post("/auth/login", json=credentials).status_code == 200
    assert _taken(sink) == [("login_succeeded", {})]


def test_group_view_and_join(client, sink, community, make_user, auth_headers) -> None:
    group, _ = community
    headers = auth_headers(make_user("analytics-member@example.com"))

    client.get(f"/groups/{group.id}", headers=headers)
    client.post(f"/groups/{group.id}/members", headers=headers)
    client.post(f"/groups/{group.id}/members", headers=headers)
    client.get(f"/groups/{group.id}", headers=headers)
    assert _taken(sink) == [
        ("group_viewed", {"is_member": False}),
        ("group_joined", {}),
        ("group_viewed", {"is_member": True}),
    ]

    assert client.get(f"/groups/{uuid4()}", headers=headers).status_code == 404
    assert client.get(f"/groups/{group.id}").status_code == 401
    assert client.post(f"/groups/{uuid4()}/members", headers=headers).status_code == 404
    assert client.get("/groups", headers=headers).status_code == 200
    assert _taken(sink) == []


@pytest.mark.parametrize(
    ("status", "status_code", "expected"),
    [
        (MembershipStatus.PENDING, 200, [("group_joined", {})]),
        (MembershipStatus.BANNED, 403, []),
    ],
)
def test_group_join_from_an_existing_membership(
    client, db_session, sink, community, make_user, auth_headers, status, status_code, expected
) -> None:
    group, _ = community
    user = make_user("analytics-existing@example.com")
    membership_crud.create_membership(
        db_session, user_id=user.id, group_id=group.id, role=MembershipRole.MEMBER, status=status
    )

    response = client.post(f"/groups/{group.id}/members", headers=auth_headers(user))

    assert response.status_code == status_code
    assert _taken(sink) == expected


def test_event_view_and_join(client, sink, community, make_user, auth_headers) -> None:
    _, event = community
    headers = auth_headers(make_user("analytics-guest@example.com"))

    client.get(f"/events/{event.id}")
    client.get(f"/events/{event.id}", headers=headers)
    client.post(f"/events/{event.id}/join", headers=headers)
    client.post(f"/events/{event.id}/join", headers=headers)
    assert _taken(sink) == [
        ("event_viewed", {"authenticated": False}),
        ("event_viewed", {"authenticated": True}),
        ("event_joined", {}),
    ]

    assert client.get(f"/events/{uuid4()}").status_code == 404
    assert client.post(f"/events/{uuid4()}/join", headers=headers).status_code == 404
    assert client.post(f"/events/{event.id}/join").status_code == 401
    assert _taken(sink) == []


def test_discover_usage(client, sink, community) -> None:
    def feed(**flags) -> tuple[str, dict]:
        base = {"has_category": False, "has_city": False, "has_date": False, "has_results": True}
        return ("discover_viewed", {"surface": "feed", **base, **flags})

    today = datetime.now(UTC).date().isoformat()
    client.get("/discover")
    client.get("/discover", params={"category": "Music", "city": "Istanbul"})
    client.get("/discover", params={"date_from": today})
    client.get("/discover", params={"category": "Nothing here"})
    assert _taken(sink) == [
        feed(),
        feed(has_category=True, has_city=True),
        feed(has_date=True),
        feed(has_category=True, has_results=False),
    ]

    client.get("/discover/nearby", params={"lat": 41.0, "lon": 28.9})
    client.get("/discover/nearby", params={"lat": -41.0, "lon": 28.9, "category": "Music"})
    assert _taken(sink) == [
        feed(surface="nearby"),
        feed(surface="nearby", has_category=True, has_results=False),
    ]

    assert client.get("/discover", params={"is_paid": True}).status_code == 400
    assert client.get("/discover/nearby", params={"lat": 100, "lon": 0}).status_code == 422
    assert _taken(sink) == []


def test_written_lines_contain_no_personal_data(
    client, community, make_user, auth_headers
) -> None:
    group, event = community
    user = make_user("sentinel-person@example.com")
    headers = auth_headers(user)
    stream = io.StringIO()
    previous = analytics.set_analytics_sink(analytics.JsonLineAnalyticsSink(stream))
    try:
        client.post("/auth/login", json={"email": user.email, "password": PASSWORD})
        client.get(f"/groups/{group.id}", headers=headers)
        client.post(f"/groups/{group.id}/members", headers=headers)
        client.get(f"/events/{event.id}", headers=headers)
        client.post(f"/events/{event.id}/join", headers=headers)
        client.get("/discover", params={"city": "Sentinelville", "category": "Sentinelcat"})
        client.get("/discover/nearby", params={"lat": 41.01234, "lon": 28.98765})
    finally:
        analytics.set_analytics_sink(previous)

    written = stream.getvalue()
    assert len(written.splitlines()) == 7
    for value in (
        str(user.id), str(group.id), str(event.id), user.email, user.full_name, group.name,
        event.title, "entinel", "41.0", "28.9", "testclient",
    ):
        assert value not in written


def test_requests_succeed_when_the_sink_fails(client, community, make_user, auth_headers) -> None:
    class BrokenSink:
        def write(self, event) -> None:
            raise RuntimeError("sink is down")

    group, event = community
    user = make_user("analytics-broken@example.com")
    headers = auth_headers(user)
    previous = analytics.set_analytics_sink(BrokenSink())
    try:
        responses = [
            client.post("/auth/login", json={"email": user.email, "password": PASSWORD}),
            client.get(f"/groups/{group.id}", headers=headers),
            client.post(f"/groups/{group.id}/members", headers=headers),
            client.get(f"/events/{event.id}", headers=headers),
            client.post(f"/events/{event.id}/join", headers=headers),
            client.get("/discover"),
            client.get("/discover/nearby", params={"lat": 41.0, "lon": 28.9}),
        ]
    finally:
        analytics.set_analytics_sink(previous)
    assert [response.status_code for response in responses] == [200] * 7
