from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError

from app.core.config import DEFAULT_GALLERY_UPLOAD_DIR, Settings, settings
from app.crud import group as group_crud
from app.crud import group_moderator as moderator_crud
from app.crud import membership as membership_crud
from app.services.storage import LocalDiskStorage, MAX_IMAGE_BYTES, detect_image_type
from app.utils.enums import MembershipRole, MembershipStatus, UserRole

PNG = b"\x89PNG\r\n\x1a\n" + b"test"


def test_empty_upload_dir_uses_the_default():
    assert Settings(GALLERY_UPLOAD_DIR="").GALLERY_UPLOAD_DIR == DEFAULT_GALLERY_UPLOAD_DIR


@pytest.mark.parametrize("key", ["0x" + "a" * 30 + ".png", "+" + "a" * 31 + ".png", "../" + "a" * 29 + ".png", "a" * 32 + ".png\n", "a" * 32 + ".gif"])
def test_malformed_storage_keys_are_rejected(tmp_path: Path, key):
    with pytest.raises(ValueError):
        LocalDiskStorage(tmp_path).path(key)


def test_magic_bytes_and_private_storage(tmp_path: Path):
    assert detect_image_type(PNG) == "image/png"
    assert detect_image_type(b"\xff\xd8\xffrest") == "image/jpeg"
    assert detect_image_type(b"RIFFxxxxWEBPrest") == "image/webp"
    assert detect_image_type(b"not an image") is None
    storage = LocalDiskStorage(tmp_path)
    key = storage.save(PNG, "image/png")
    assert key.endswith(".png") and len(key) == 36
    assert storage.path(key).read_bytes() == PNG
    with pytest.raises(ValueError):
        storage.path("../secret.png")
    storage.delete(key)
    assert not storage.path(key).exists()


def _group(db, owner):
    return group_crud.create_group(db, name="Gallery Test", description=None, cover_image_url=None,
                                   category=None, location=None, owner_id=owner.id)


@pytest.mark.parametrize("kind,expected", [
    ("anonymous", 401), ("outsider", 403), ("inactive", 403),
    ("member", 200), ("owner", 200), ("moderator", 200), ("admin", 200),
])
def test_gallery_view_permissions(client, db_session, make_user, auth_headers, kind, expected):
    owner = make_user("owner@example.com")
    group = _group(db_session, owner)
    actor = {"owner": owner}.get(kind)
    if kind not in {"owner", "anonymous"}:
        actor = make_user(f"{kind}@example.com", role=UserRole.ADMIN if kind == "admin" else UserRole.USER)
    if kind in {"member", "moderator", "inactive"}:
        membership_crud.ensure_group_membership(db_session, user_id=actor.id, group_id=group.id,
            role=MembershipRole.MEMBER, status=MembershipStatus.PENDING if kind == "inactive" else MembershipStatus.ACTIVE)
    if kind == "moderator":
        moderator_crud.ensure_group_moderator(db_session, group_id=group.id, user_id=actor.id, assigned_by=owner.id)
    response = client.get(f"/groups/{group.id}/gallery", headers=auth_headers(actor) if actor else {})
    assert response.status_code == expected


def test_gallery_upload_validation_capacity_and_file_access(client, db_session, make_user, auth_headers, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "GALLERY_UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(settings, "GALLERY_MAX_IMAGES_PER_GROUP", 1)
    owner = make_user("owner@example.com")
    member = make_user("member@example.com")
    outsider = make_user("outsider@example.com")
    group = _group(db_session, owner)
    membership_crud.ensure_group_membership(db_session, user_id=member.id, group_id=group.id,
                                             role=MembershipRole.MEMBER, status=MembershipStatus.ACTIVE)
    endpoint = f"/groups/{group.id}/gallery"
    headers = {**auth_headers(member), "content-type": "image/jpeg"}  # wrong on purpose: magic bytes decide
    assert client.post(endpoint, content=b"bad", headers=headers).status_code == 415
    assert client.post(endpoint, content=PNG + b"a" * MAX_IMAGE_BYTES, headers=headers).status_code == 413
    assert client.post(endpoint, content=PNG, headers=auth_headers(outsider)).status_code == 403
    uploaded = client.post(endpoint, content=PNG, headers=headers)
    assert uploaded.status_code == 201
    image = uploaded.json()
    assert image["content_type"] == "image/png"
    assert image["can_delete"] is True
    assert len(list(tmp_path.iterdir())) == 1
    assert client.post(endpoint, content=PNG, headers=headers).status_code == 409
    url = image["image_url"]
    assert client.get(url).status_code == 401
    assert client.get(url, headers=auth_headers(outsider)).status_code == 403
    assert client.get(url, headers=headers).content == PNG
    assert client.get(f"{endpoint}/{uuid4()}/file", headers=headers).status_code == 404


def test_gallery_delete_permissions(client, db_session, make_user, auth_headers, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "GALLERY_UPLOAD_DIR", tmp_path)
    owner = make_user("owner@example.com")
    uploader = make_user("uploader@example.com")
    other = make_user("other@example.com")
    moderator = make_user("moderator@example.com", role=UserRole.MODERATOR)
    admin = make_user("admin@example.com", role=UserRole.ADMIN)
    group = _group(db_session, owner)
    for actor in (uploader, other, moderator):
        membership_crud.ensure_group_membership(db_session, user_id=actor.id, group_id=group.id,
                                                 role=MembershipRole.MEMBER, status=MembershipStatus.ACTIVE)
    moderator_crud.ensure_group_moderator(db_session, group_id=group.id, user_id=moderator.id, assigned_by=admin.id)
    endpoint = f"/groups/{group.id}/gallery"
    def upload():
        return client.post(endpoint, content=PNG, headers=auth_headers(uploader)).json()["id"]
    image_id = upload()
    for actor, expected in ((other, 403), (uploader, 204)):
        assert client.delete(f"{endpoint}/{image_id}", headers=auth_headers(actor)).status_code == expected
    for actor in (owner, moderator, admin):
        image_id = upload()
        assert client.delete(f"{endpoint}/{image_id}", headers=auth_headers(actor)).status_code == 204
    assert not list(tmp_path.iterdir())


def _owner_gallery(db, make_user, auth_headers, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "GALLERY_UPLOAD_DIR", tmp_path)
    owner = make_user("owner@example.com", role=UserRole.ADMIN)
    group = _group(db, owner)
    return group, f"/groups/{group.id}/gallery", auth_headers(owner)


def test_exact_size_limit_is_accepted(client, db_session, make_user, auth_headers, monkeypatch, tmp_path):
    _, endpoint, headers = _owner_gallery(db_session, make_user, auth_headers, monkeypatch, tmp_path)
    body = PNG.ljust(MAX_IMAGE_BYTES, b"a")
    response = client.post(endpoint, content=body, headers=headers)
    assert response.status_code == 201
    assert response.json()["size_bytes"] == MAX_IMAGE_BYTES


def test_concurrent_uploads_respect_capacity(client, db_session, make_user, auth_headers, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "GALLERY_MAX_IMAGES_PER_GROUP", 2)
    _, endpoint, headers = _owner_gallery(db_session, make_user, auth_headers, monkeypatch, tmp_path)
    with ThreadPoolExecutor(max_workers=6) as pool:
        codes = list(pool.map(lambda _: client.post(endpoint, content=PNG, headers=headers).status_code, range(6)))
    assert sorted(codes) == [201, 201, 409, 409, 409, 409]
    assert len(list(tmp_path.iterdir())) == 2


def test_failed_database_write_removes_the_stored_file(client, db_session, make_user, auth_headers, monkeypatch, tmp_path):
    _, endpoint, headers = _owner_gallery(db_session, make_user, auth_headers, monkeypatch, tmp_path)
    assert client.post(endpoint, content=PNG, headers=headers).status_code == 201
    stored = next(tmp_path.iterdir()).name
    original_save = LocalDiskStorage.save

    def save_with_duplicate_key(self, data, content_type):
        written = self.path(original_save(self, data, content_type))
        duplicate_root = tmp_path / "duplicate"
        duplicate_root.mkdir()
        written.rename(duplicate_root / stored)
        monkeypatch.setattr(self, "root", duplicate_root)
        return stored  # Violates the unique constraint on storage_key.

    monkeypatch.setattr(LocalDiskStorage, "save", save_with_duplicate_key)
    with pytest.raises(IntegrityError):
        client.post(endpoint, content=PNG, headers=headers)
    assert list((tmp_path / "duplicate").iterdir()) == []
    assert len(client.get(endpoint, headers=headers).json()) == 1


def test_missing_records_and_files_return_404(client, db_session, make_user, auth_headers, monkeypatch, tmp_path):
    group, endpoint, headers = _owner_gallery(db_session, make_user, auth_headers, monkeypatch, tmp_path)
    other_group = _group(db_session, group.owner)
    image = client.post(endpoint, content=PNG, headers=headers).json()
    assert client.delete(f"/groups/{other_group.id}/gallery/{image['id']}", headers=headers).status_code == 404
    assert client.get(f"/groups/{uuid4()}/gallery", headers=headers).status_code == 404
    next(tmp_path.iterdir()).unlink()
    assert client.get(image["image_url"], headers=headers).status_code == 404
    # A file that is already gone must not block deleting the record.
    assert client.delete(f"{endpoint}/{image['id']}", headers=headers).status_code == 204
    assert client.delete(f"{endpoint}/{image['id']}", headers=headers).status_code == 404


def test_file_delete_failure_does_not_fail_the_request(client, db_session, make_user, auth_headers, monkeypatch, tmp_path):
    _, endpoint, headers = _owner_gallery(db_session, make_user, auth_headers, monkeypatch, tmp_path)
    image = client.post(endpoint, content=PNG, headers=headers).json()

    def denied(self, missing_ok=False):
        raise PermissionError("read-only storage")

    monkeypatch.setattr(Path, "unlink", denied)
    assert client.delete(f"{endpoint}/{image['id']}", headers=headers).status_code == 204
    assert client.get(endpoint, headers=headers).json() == []


def test_deleting_a_group_removes_its_gallery_files(client, db_session, make_user, auth_headers, monkeypatch, tmp_path):
    group, endpoint, headers = _owner_gallery(db_session, make_user, auth_headers, monkeypatch, tmp_path)
    for _ in range(2):
        assert client.post(endpoint, content=PNG, headers=headers).status_code == 201
    assert client.delete(f"/groups/{group.id}", headers=headers).status_code == 204
    assert list(tmp_path.iterdir()) == []
