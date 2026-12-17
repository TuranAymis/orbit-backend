from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser, DBSession
from app.core.config import settings
from app.core.exceptions import AuthorizationError, ResourceNotFoundError
from app.crud import group as group_crud
from app.crud import group_moderator as moderator_crud
from app.crud import membership as membership_crud
from app.models.group import Group
from app.models.group_gallery_image import GroupGalleryImage
from app.models.user import User
from app.services.storage import IMAGE_TYPES, LocalDiskStorage, MAX_IMAGE_BYTES, detect_image_type
from app.utils.enums import MembershipRole, MembershipStatus, UserRole


router = APIRouter(prefix="/groups/{group_id}/gallery", tags=["Group Gallery"])
UPLOAD_OPENAPI = {
    "requestBody": {
        "required": True,
        "content": {mime: {"schema": {"type": "string", "format": "binary"}} for mime in IMAGE_TYPES},
    }
}


class GalleryImageRead(BaseModel):
    id: UUID
    group_id: UUID
    uploader_id: UUID
    content_type: str
    size_bytes: int
    created_at: datetime
    image_url: str
    can_delete: bool


def _active_membership(db: Session, group_id: UUID, user: User):
    membership = membership_crud.get_membership_by_user_group(db, user_id=user.id, group_id=group_id)
    return membership if membership is not None and membership.status == MembershipStatus.ACTIVE else None


def _require_viewer(db: Session, group_id: UUID, user: User) -> Group:
    group = group_crud.get_group(db, group_id)
    if user.role != UserRole.ADMIN and _active_membership(db, group_id, user) is None:
        raise AuthorizationError("Active group membership is required to view the gallery.")
    return group


def _require_uploader(group_id: UUID, db: DBSession, current_user: CurrentUser) -> Group:
    # Uploads are for active group members only; the global admin exception applies to viewing and deleting, not uploading.
    group = group_crud.get_group(db, group_id)
    if _active_membership(db, group_id, current_user) is None:
        raise AuthorizationError("Only active group members can upload to the gallery.")
    # End the read transaction so a slow upload does not hold a pooled connection.
    db.commit()
    return group


UploaderGroup = Annotated[Group, Depends(_require_uploader)]


async def _read_image_body(request: Request, _group: UploaderGroup) -> bytes:
    # Depends on the uploader check, so nothing is read for unauthorized callers.
    # The declared length is a fast path only: chunked requests have none, so the stream is counted too.
    too_large = HTTPException(status_code=413, detail="Images must be 5 MB or smaller.")
    declared_length = request.headers.get("content-length", "")
    if declared_length.isdigit() and int(declared_length) > MAX_IMAGE_BYTES:
        raise too_large
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_IMAGE_BYTES:
            raise too_large
        body += chunk
    return bytes(body)


ImageBody = Annotated[bytes, Depends(_read_image_body)]


def _is_manager(db: Session, group: Group, user: User) -> bool:
    if user.role == UserRole.ADMIN:
        return True
    membership = _active_membership(db, group.id, user)
    if membership is None:
        return False
    if group.owner_id == user.id or membership.role in {MembershipRole.OWNER, MembershipRole.ADMIN}:
        return True
    return moderator_crud.get_group_moderator(db, group_id=group.id, user_id=user.id) is not None


def _read(image: GroupGalleryImage, user: User, *, is_manager: bool) -> GalleryImageRead:
    return GalleryImageRead(
        id=image.id, group_id=image.group_id, uploader_id=image.uploader_id,
        content_type=image.content_type, size_bytes=image.size_bytes, created_at=image.created_at,
        image_url=f"/groups/{image.group_id}/gallery/{image.id}/file",
        can_delete=image.uploader_id == user.id or is_manager,
    )


def _image(db: Session, group_id: UUID, image_id: UUID) -> GroupGalleryImage:
    image = db.get(GroupGalleryImage, image_id)
    if image is None or image.group_id != group_id:
        raise ResourceNotFoundError("Gallery image not found.")
    return image


@router.get("", response_model=list[GalleryImageRead])
def list_gallery(group_id: UUID, db: DBSession, current_user: CurrentUser) -> list[GalleryImageRead]:
    group = _require_viewer(db, group_id, current_user)
    images = db.scalars(
        select(GroupGalleryImage)
        .where(GroupGalleryImage.group_id == group_id)
        .order_by(GroupGalleryImage.created_at.desc(), GroupGalleryImage.id.desc())
    ).all()
    is_manager = _is_manager(db, group, current_user)
    return [_read(image, current_user, is_manager=is_manager) for image in images]


@router.post("", response_model=GalleryImageRead, status_code=status.HTTP_201_CREATED, openapi_extra=UPLOAD_OPENAPI)
def upload_image(
    group_id: UUID, data: ImageBody, group: UploaderGroup, db: DBSession, current_user: CurrentUser
) -> GalleryImageRead:
    # The request body is the raw image. The declared Content-Type is not trusted; magic bytes decide.
    content_type = detect_image_type(data)
    if content_type is None:
        raise HTTPException(status_code=415, detail="Only JPEG, PNG and WebP images are supported.")
    # Lock the group row so simultaneous uploads cannot both pass the capacity check.
    # key_share lets joins and other rows referencing the group proceed; group delete still waits.
    # This handler is sync on purpose: waiting for the lock must not block the event loop.
    if db.scalar(select(Group.id).where(Group.id == group_id).with_for_update(key_share=True)) is None:
        raise ResourceNotFoundError("Group not found.")
    count = db.scalar(
        select(func.count()).select_from(GroupGalleryImage).where(GroupGalleryImage.group_id == group_id)
    )
    if count >= settings.GALLERY_MAX_IMAGES_PER_GROUP:
        raise HTTPException(status_code=409, detail="Group gallery is full.")
    is_manager = _is_manager(db, group, current_user)
    storage = LocalDiskStorage(settings.GALLERY_UPLOAD_DIR)
    key = storage.save(data, content_type)
    try:
        image = GroupGalleryImage(
            group_id=group_id, uploader_id=current_user.id, storage_key=key,
            content_type=content_type, size_bytes=len(data),
        )
        db.add(image)
        db.flush()
        db.refresh(image)
        result = _read(image, current_user, is_manager=is_manager)
        db.commit()
    except Exception:
        db.rollback()
        storage.delete(key)
        raise
    return result


@router.get("/{image_id}/file")
def serve_image(group_id: UUID, image_id: UUID, db: DBSession, current_user: CurrentUser) -> FileResponse:
    _require_viewer(db, group_id, current_user)
    image = _image(db, group_id, image_id)
    path = LocalDiskStorage(settings.GALLERY_UPLOAD_DIR).path(image.storage_key)
    if not path.is_file():
        raise ResourceNotFoundError("Gallery image file not found.")
    return FileResponse(path, media_type=image.content_type, headers={"Cache-Control": "private, no-store"})


@router.delete("/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_image(group_id: UUID, image_id: UUID, db: DBSession, current_user: CurrentUser) -> Response:
    group = _require_viewer(db, group_id, current_user)
    image = _image(db, group_id, image_id)
    if image.uploader_id != current_user.id and not _is_manager(db, group, current_user):
        raise AuthorizationError("Only the uploader or a group manager can delete this image.")
    key = db.scalar(
        delete(GroupGalleryImage).where(GroupGalleryImage.id == image_id).returning(GroupGalleryImage.storage_key)
    )
    db.commit()
    if key is None:  # A concurrent request deleted it first.
        raise ResourceNotFoundError("Gallery image not found.")
    LocalDiskStorage(settings.GALLERY_UPLOAD_DIR).delete(key)
    return Response(status_code=204)
