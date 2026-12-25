from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Query, Response, status
from sqlalchemy import select

from app.api.deps import CurrentAdmin, CurrentUser, DBSession, OptionalCurrentUser
from app.core import analytics
from app.core.config import settings
from app.core.exceptions import AuthorizationError
from app.crud import chat_room_state as chat_room_state_crud
from app.crud import event as event_crud
from app.crud import group as group_crud
from app.crud import group_moderator as group_moderator_crud
from app.crud import membership as membership_crud
from app.crud import user as user_crud
from app.api.routes.events import can_create_events_in_group
from app.models.group import Group
from app.models.group_gallery_image import GroupGalleryImage
from app.schemas.group import GroupCreate, GroupRead, GroupUpdate
from app.schemas.group import (
    GroupDetailResponse,
    GroupEventPreviewResponse,
    GroupFounderResponse,
    GroupJoinResponse,
    GroupListResponse,
    GroupMembershipMutationResponse,
    GroupMemberPreviewResponse,
    GroupMemberResponse,
    GroupStatsResponse,
)
from app.utils.enums import ChatRoomType, MembershipRole, MembershipStatus
from app.services.badge_service import evaluate_badges_best_effort
from app.services.storage import LocalDiskStorage
from datetime import UTC, datetime


router = APIRouter(prefix="/groups", tags=["Groups"])


@router.post("", response_model=GroupRead, status_code=status.HTTP_201_CREATED)
def create_group(
    payload: GroupCreate,
    background_tasks: BackgroundTasks,
    db: DBSession,
    current_user: CurrentAdmin,
) -> GroupRead:
    group = group_crud.create_group(
        db,
        name=payload.name,
        description=payload.description,
        cover_image_url=payload.cover_image_url,
        category=payload.category,
        location=payload.location,
        city=payload.city,
        latitude=payload.latitude,
        longitude=payload.longitude,
        owner_id=current_user.id,
    )
    evaluate_badges_best_effort(db, current_user.id)
    from app.services.push_dispatcher import dispatch_in_background
    background_tasks.add_task(dispatch_in_background, [current_user.id], "group",
                              "Grup oluşturuldu", group.name, "group", group.id)
    return group


@router.get("", response_model=list[GroupListResponse])
def list_groups(
    db: DBSession,
    current_user: OptionalCurrentUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
) -> list[GroupListResponse]:
    groups = group_crud.list_groups(db, skip=skip, limit=limit)
    active_group_ids = (
        membership_crud.list_active_group_ids_by_user(db, user_id=current_user.id)
        if current_user is not None and groups else set()
    )
    return [
        GroupListResponse(
            id=group.id,
            name=group.name,
            description=group.description,
            member_count=membership_crud.count_memberships_by_group(db, group_id=group.id),
            image_url=group.cover_image_url,
            is_joined=group.id in active_group_ids,
        )
        for group in groups
    ]


@router.get("/{group_id}", response_model=GroupDetailResponse)
def get_group(group_id: UUID, db: DBSession, current_user: CurrentUser) -> GroupDetailResponse:
    group = group_crud.get_group(db, group_id)
    members = membership_crud.list_group_users(db, group_id=group.id)
    member_count = len(members)
    membership = membership_crud.get_membership_by_user_group(
        db,
        user_id=current_user.id,
        group_id=group.id,
    )
    upcoming_events = event_crud.list_upcoming_events_by_group(
        db,
        group_id=group.id,
        from_time=datetime.now(UTC),
    )
    is_joined = membership is not None and membership.status == MembershipStatus.ACTIVE
    response = GroupDetailResponse(
        id=group.id,
        name=group.name,
        description=group.description,
        cover_image_url=group.cover_image_url,
        member_count=member_count,
        is_joined=is_joined,
        category=group.category,
        location=group.location,
        can_create_events=can_create_events_in_group(db, group.id, current_user),
        founder=GroupFounderResponse(id=group.owner.id, name=group.owner.full_name),
        stats=GroupStatsResponse(posts=0, events=len(group.events), members=member_count),
        upcoming_events=[
            GroupEventPreviewResponse(
                id=event.id,
                title=event.title,
                starts_at=event.start_time,
            )
            for event in upcoming_events
        ],
        gallery_preview=[],
        member_preview=[
            GroupMemberPreviewResponse(
                id=member.id,
                name=member.full_name,
                avatar_url=member.avatar_url,
            )
            for member in members[:5]
        ],
    )
    analytics.track(analytics.GROUP_VIEWED, is_member=is_joined)
    return response


@router.put("/{group_id}", response_model=GroupRead)
def update_group(
    group_id: UUID,
    payload: GroupUpdate,
    db: DBSession,
    current_user: CurrentUser,
) -> GroupRead:
    group = group_crud.get_group(db, group_id)
    if group.owner_id != current_user.id:
        raise AuthorizationError("Only the group owner can update this group.")

    return group_crud.update_group(
        db,
        db_obj=group,
        update_data=payload.model_dump(exclude_unset=True),
    )


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(
    group_id: UUID,
    db: DBSession,
    current_user: CurrentAdmin,
) -> Response:
    group = group_crud.get_group(db, group_id)
    for event in group.events:
        chat_room_state_crud.delete_chat_room_states_for_room(
            db,
            room_type=ChatRoomType.EVENT,
            room_id=event.id,
        )
    chat_room_state_crud.delete_chat_room_states_for_room(
        db,
        room_type=ChatRoomType.GROUP,
        room_id=group_id,
    )
    # Uploads take the same lock, so no image can be added between this read and the delete.
    db.execute(select(Group.id).where(Group.id == group_id).with_for_update())
    gallery_keys = db.scalars(
        select(GroupGalleryImage.storage_key).where(GroupGalleryImage.group_id == group_id)
    ).all()
    group_crud.delete_group(db, db_obj=group)
    storage = LocalDiskStorage(settings.GALLERY_UPLOAD_DIR)
    for key in gallery_keys:
        storage.delete(key)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{group_id}/members", response_model=GroupMembershipMutationResponse)
def join_group(
    group_id: UUID,
    db: DBSession,
    current_user: CurrentUser,
) -> GroupMembershipMutationResponse:
    group_crud.get_group(db, group_id)
    existing_membership = membership_crud.get_membership_by_user_group(
        db,
        user_id=current_user.id,
        group_id=group_id,
    )
    if existing_membership is not None and existing_membership.status == MembershipStatus.BANNED:
        raise AuthorizationError("You are banned from this group.")
    # Read before the update below, which changes this same object (pending -> active).
    was_active = (
        existing_membership is not None
        and existing_membership.status == MembershipStatus.ACTIVE
    )
    membership_crud.ensure_group_membership(
        db,
        user_id=current_user.id,
        group_id=group_id,
        role=MembershipRole.MEMBER,
        status=MembershipStatus.ACTIVE,
    )
    if not was_active:
        analytics.track(analytics.GROUP_JOINED)
    evaluate_badges_best_effort(db, current_user.id)
    return GroupMembershipMutationResponse(
        success=True,
        group_id=group_id,
        is_joined=True,
        member_count=membership_crud.count_memberships_by_group(db, group_id=group_id),
        action="already_joined" if existing_membership is not None else "joined",
    )


@router.delete("/{group_id}/members/me", response_model=GroupMembershipMutationResponse)
def leave_group(
    group_id: UUID,
    db: DBSession,
    current_user: CurrentUser,
) -> GroupMembershipMutationResponse:
    group_crud.get_group(db, group_id)
    removed = membership_crud.remove_group_membership(
        db,
        user_id=current_user.id,
        group_id=group_id,
    )
    return GroupMembershipMutationResponse(
        success=True,
        group_id=group_id,
        is_joined=False,
        member_count=membership_crud.count_memberships_by_group(db, group_id=group_id),
        action="left" if removed else "already_left",
    )


@router.get("/{group_id}/members", response_model=list[GroupMemberResponse])
def list_group_members(
    group_id: UUID,
    db: DBSession,
    current_user: CurrentUser,
) -> list[GroupMemberResponse]:
    group_crud.get_group(db, group_id)
    return [
        GroupMemberResponse(
            id=user.id,
            name=user.full_name,
            avatar_url=user.avatar_url,
        )
        for user in membership_crud.list_group_users(db, group_id=group_id)
    ]


@router.post("/{group_id}/moderators/{user_id}", response_model=GroupJoinResponse)
def assign_group_moderator(
    group_id: UUID,
    user_id: UUID,
    db: DBSession,
    current_user: CurrentAdmin,
) -> GroupJoinResponse:
    group_crud.get_group(db, group_id)
    user_crud.get_user(db, user_id)
    group_moderator_crud.ensure_group_moderator(
        db,
        group_id=group_id,
        user_id=user_id,
        assigned_by=current_user.id,
    )
    return GroupJoinResponse(success=True)


@router.delete("/{group_id}/moderators/{user_id}", response_model=GroupJoinResponse)
def remove_group_moderator(
    group_id: UUID,
    user_id: UUID,
    db: DBSession,
    current_user: CurrentAdmin,
) -> GroupJoinResponse:
    group_crud.get_group(db, group_id)
    user_crud.get_user(db, user_id)
    group_moderator_crud.remove_group_moderator(
        db,
        group_id=group_id,
        user_id=user_id,
    )
    return GroupJoinResponse(success=True)
