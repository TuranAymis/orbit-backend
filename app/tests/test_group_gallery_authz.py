import pytest

from app.core.config import settings
from app.crud import group as group_crud
from app.crud import membership as membership_crud
from app.services.storage import MAX_IMAGE_BYTES
from app.utils.enums import MembershipLevel, MembershipRole, MembershipStatus, UserRole

PNG = b"\x89PNG\r\n\x1a\n" + b"test"


def _group(db, owner):
    return group_crud.create_group(db, name="Gallery Authz", description=None, cover_image_url=None,
                                   category=None, location=None, owner_id=owner.id)


def _upload(client, group_id, headers):
    return client.post(f"/groups/{group_id}/gallery", content=PNG, headers={**headers, "content-type": "image/png"})


@pytest.mark.parametrize(
    ("kind", "expected"),
    [
        ("admin_non_member", 403),
        ("paid_non_member", 403),
        ("pending_member", 403),
        ("banned_member", 403),
        ("free_active_member", 201),
        ("paid_active_member", 201),
        ("admin_active_member", 201),
    ],
)
def test_upload_requires_active_membership_not_subscription_or_global_role(
    client, db_session, make_user, auth_headers, monkeypatch, tmp_path, kind, expected
):
    monkeypatch.setattr(settings, "GALLERY_UPLOAD_DIR", tmp_path)
    owner = make_user("owner@example.com")
    group = _group(db_session, owner)
    actor_role = UserRole.ADMIN if kind.startswith("admin") else UserRole.USER
    actor_level = MembershipLevel.PAID if "paid" in kind else MembershipLevel.FREE
    actor = make_user(f"{kind}@example.com", role=actor_role, membership_level=actor_level)
    status_by_kind = {
        "pending_member": MembershipStatus.PENDING,
        "banned_member": MembershipStatus.BANNED,
        "free_active_member": MembershipStatus.ACTIVE,
        "paid_active_member": MembershipStatus.ACTIVE,
        "admin_active_member": MembershipStatus.ACTIVE,
    }
    if kind in status_by_kind:
        membership_crud.ensure_group_membership(db_session, user_id=actor.id, group_id=group.id,
                                                 role=MembershipRole.MEMBER, status=status_by_kind[kind])

    assert _upload(client, group.id, auth_headers(actor)).status_code == expected


def _chunked(data: bytes, size: int = 64 * 1024):
    for start in range(0, len(data), size):
        yield data[start:start + size]


def test_chunked_requests_without_content_length_are_capped_and_valid_ones_still_work(
    client, db_session, make_user, auth_headers, monkeypatch, tmp_path
):
    monkeypatch.setattr(settings, "GALLERY_UPLOAD_DIR", tmp_path)
    owner = make_user("owner@example.com")
    member = make_user("member@example.com")
    group = _group(db_session, owner)
    membership_crud.ensure_group_membership(db_session, user_id=member.id, group_id=group.id,
                                             role=MembershipRole.MEMBER, status=MembershipStatus.ACTIVE)
    endpoint = f"/groups/{group.id}/gallery"
    chunked_headers = {**auth_headers(member), "content-type": "image/png"}

    # Generator bodies are sent with chunked transfer encoding, so no Content-Length is declared.
    oversized = client.post(endpoint, content=_chunked(b"0" * (MAX_IMAGE_BYTES + 1)), headers=chunked_headers)
    assert oversized.status_code == 413
    assert not list(tmp_path.iterdir())

    valid = client.post(endpoint, content=_chunked(PNG), headers=chunked_headers)
    assert valid.status_code == 201
    assert len(list(tmp_path.iterdir())) == 1


def test_oversized_declared_body_is_rejected_before_reading(client, db_session, make_user, auth_headers, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "GALLERY_UPLOAD_DIR", tmp_path)
    owner = make_user("owner@example.com")
    member = make_user("member@example.com")
    outsider = make_user("outsider@example.com")
    group = _group(db_session, owner)
    membership_crud.ensure_group_membership(db_session, user_id=member.id, group_id=group.id,
                                             role=MembershipRole.MEMBER, status=MembershipStatus.ACTIVE)
    endpoint = f"/groups/{group.id}/gallery"
    body = b"0" * (MAX_IMAGE_BYTES + 1)
    image_headers = {"content-type": "image/png"}

    too_big = client.post(endpoint, content=body, headers={**auth_headers(member), **image_headers})
    assert too_big.status_code == 413
    # Authorization still runs before the size check, so an outsider learns nothing about the limit.
    assert client.post(endpoint, content=body, headers={**auth_headers(outsider), **image_headers}).status_code == 403
    assert not list(tmp_path.iterdir())
